"""Ölçüm için ücretsiz, çevrimdışı LLM sunucusu (OpenAI uyumlu /v1/chat/completions).

Diskte bulunan int8 (quanto) Gemma 3 dosyasını yükler. Ekran kartına sığmayan katmanlar
her adımda RAM'den aktarılır; aynı anda gelen istekler tek grup olarak üretilir.
Uygulamanın parçası değildir ve uygulama için gerekmez. PyTorch, transformers ve
safetensors kurulu bir Python ister:

    python eval/yerel_model_sunucusu.py --klasor <model klasörü> --port 8199
"""
import argparse
import json
import queue
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import torch
import torch.nn.functional as F
from safetensors import safe_open
from transformers import AutoTokenizer, Gemma3ForCausalLM, Gemma3TextConfig, StoppingCriteria

PREFIX = "model.language_model."


class Int8Linear(torch.nn.Module):
    """Linear layer whose int8 weight stays on the GPU or is streamed from RAM."""

    def __init__(self, data, scale, resident):
        super().__init__()
        self.data = data.cuda() if resident else data.pin_memory()
        self.scale = scale.to(torch.bfloat16).cuda()

    def forward(self, x):
        weight = self.data.cuda(non_blocking=True).to(torch.bfloat16).mul_(self.scale)
        return F.linear(x, weight)


def load(folder: Path, reserve_gb: float):
    config = Gemma3TextConfig(**json.loads((folder / "config_light.json").read_text()))
    config._attn_implementation = "sdpa"
    with torch.device("meta"):
        model = Gemma3ForCausalLM(config)
    with safe_open(next(folder.glob("*.safetensors")), "pt") as file:
        def put(name, tensor):
            parent, _, leaf = name.rpartition(".")
            setattr(model.get_submodule(parent), leaf, torch.nn.Parameter(tensor.to(torch.bfloat16).cuda(), requires_grad=False))
        put("model.embed_tokens.weight", file.get_tensor(PREFIX + "embed_tokens.weight"))
        put("model.norm.weight", file.get_tensor(PREFIX + "norm.weight"))
        model.lm_head.weight = model.model.embed_tokens.weight
        model.model.embed_tokens.embed_scale = torch.tensor(config.hidden_size ** 0.5, dtype=torch.bfloat16, device="cuda")
        model.model.rotary_emb = type(model.model.rotary_emb)(config=config).cuda()
        local = Gemma3TextConfig(**config.to_dict())
        local.rope_theta, local.rope_scaling = config.rope_local_base_freq, {"rope_type": "default"}
        model.model.rotary_emb_local = type(model.model.rotary_emb)(config=local).cuda()
        keys, resident_layers = list(file.keys()), 0
        for i in range(config.num_hidden_layers):
            resident = torch.cuda.mem_get_info()[0] > reserve_gb * 1024 ** 3
            resident_layers += resident
            start = f"{PREFIX}layers.{i}."
            for key in (k for k in keys if k.startswith(start)):
                name = "model." + key[len(PREFIX):]
                if key.endswith(".weight._data"):
                    base = name[:-len(".weight._data")]
                    parent, _, leaf = base.rpartition(".")
                    layer = Int8Linear(file.get_tensor(key), file.get_tensor(key[:-4] + "scale"), resident)
                    setattr(model.get_submodule(parent), leaf, layer)
                elif key.endswith("norm.weight"):
                    put(name, file.get_tensor(key))
    print(f"{resident_layers}/{config.num_hidden_layers} katman ekran kartında", flush=True)
    return model.eval()


class SqlBlockClosed(StoppingCriteria):
    """End a row once its ```sql block is closed: the application reads only that block."""

    def __init__(self, tokenizer, start):
        self.tokenizer, self.start = tokenizer, start

    def __call__(self, input_ids, scores, **_):
        texts = self.tokenizer.batch_decode(input_ids[:, self.start:], skip_special_tokens=True)
        steps = input_ids.shape[1] - self.start
        if steps % 20 == 0:
            print(f"  {steps}. adım", flush=True)
        return torch.tensor([t.count("```") >= 2 for t in texts], device=input_ids.device)


class Engine:
    def __init__(self, model, tokenizer, batch: int):
        self.model, self.tokenizer, self.batch = model, tokenizer, batch
        self.jobs: queue.Queue = queue.Queue()
        threading.Thread(target=self.run, daemon=True).start()

    def ask(self, messages, max_tokens):
        done = queue.Queue()
        self.jobs.put((messages, max_tokens, done))
        result = done.get()
        if isinstance(result, Exception):
            raise result
        return result

    def run(self):
        while True:
            jobs = [self.jobs.get()]
            deadline = time.monotonic() + 0.7
            while len(jobs) < self.batch and (left := deadline - time.monotonic()) > 0:
                try:
                    jobs.append(self.jobs.get(timeout=left))
                except queue.Empty:
                    break
            try:
                answers = self.generate_in_parts([j[0] for j in jobs], max(j[1] for j in jobs))
            except Exception as error:
                answers = [error] * len(jobs)
            for (_, _, done), answer in zip(jobs, answers):
                done.put(answer)

    def generate_in_parts(self, conversations, max_tokens):
        """Halve the batch when it does not fit on the card; answers stay the same, only slower."""
        try:
            return self.generate(conversations, max_tokens)
        except torch.OutOfMemoryError:
            if len(conversations) == 1:
                raise
        half = len(conversations) // 2
        print(f"  bellek yetmedi, {len(conversations)} istek ikiye bölündü", flush=True)
        return self.generate_in_parts(conversations[:half], max_tokens) + self.generate_in_parts(conversations[half:], max_tokens)

    @torch.inference_mode()
    def generate(self, conversations, max_tokens):
        started = time.monotonic()
        torch.cuda.empty_cache()
        texts = [self.tokenizer.apply_chat_template(c, tokenize=False, add_generation_prompt=True) for c in conversations]
        inputs = self.tokenizer(texts, return_tensors="pt", padding=True, padding_side="left", add_special_tokens=False).to("cuda")
        output = self.model.generate(**inputs, max_new_tokens=max_tokens, do_sample=False, eos_token_id=[1, 106],
                                     pad_token_id=self.tokenizer.pad_token_id, disable_compile=True,
                                     stopping_criteria=[SqlBlockClosed(self.tokenizer, inputs["input_ids"].shape[1])])
        new = output[:, inputs["input_ids"].shape[1]:]
        print(f"{len(texts)} istek, {new.shape[1]} adım, {time.monotonic() - started:.1f} sn", flush=True)
        return self.tokenizer.batch_decode(new, skip_special_tokens=True)


def handler(engine, name):
    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            try:
                text = engine.ask(data["messages"], min(int(data.get("max_tokens", 256)), 1200))
                status, body = 200, {"model": name, "choices": [{"index": 0, "finish_reason": "stop", "message": {"role": "assistant", "content": text}}]}
            except Exception as error:
                status, body = 500, {"error": {"message": repr(error)[:300]}}
            payload = json.dumps(body).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        def log_message(self, *_):
            pass
    return Handler


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--klasor", type=Path, required=True)
    parser.add_argument("--port", type=int, default=8199)
    parser.add_argument("--grup", type=int, default=5, help="Aynı anda üretilen cevap; bellek yetmezse azalt")
    parser.add_argument("--bos-vram", type=float, default=3.6, help="Üretim için boş bırakılacak ekran kartı belleği (GB)")
    args = parser.parse_args()
    # Without a cap the allocator's cache outgrows a small card and Windows starts paging GPU memory.
    torch.cuda.set_per_process_memory_fraction(0.8)
    tokenizer = AutoTokenizer.from_pretrained(args.klasor, local_files_only=True)
    model = load(args.klasor, args.bos_vram)
    model.generation_config.cache_implementation = None
    engine = Engine(model, tokenizer, args.grup)
    print("Hazır:", args.port, flush=True)
    ThreadingHTTPServer(("127.0.0.1", args.port), handler(engine, "gemma-3-12b-it-int8")).serve_forever()
