"""Türkçe test setinde yürütme doğruluğunu (EX) ölçer.

    python eval/olc.py --mod demo
    python eval/olc.py --mod llm        (GEMINI_API_KEY yoksa anahtarı gizli olarak sorar)
    python eval/olc.py --mod llm --adres http://127.0.0.1:8199/v1 --model gemma   (yerel sunucu)

LLM modunda ilk SQL ve öz-düzeltmeden sonraki SQL aynı çalıştırmada ayrı ayrı puanlanır.

Her soru dört sonuçtan birini alır: dogru, yanlis, red, hata (SQL çalışmadı).
Veriler geçici bir veritabanında kurulur; uygulamanın kendi veritabanına dokunulmaz.
"""
from __future__ import annotations

import argparse
import getpass
import itertools
import json
import os
import re
import sqlite3
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import app

OUTCOMES = ("dogru", "yanlis", "red", "hata")
PROFILE = "auto"  # --profil fixes one analysis profile for every question
LEVELS = ("kolay", "orta", "zor", "yanitlanamaz")


def load_questions(name: str = "sorular") -> list[dict]:
    return json.loads((HERE / f"{name}.json").read_text(encoding="utf-8"))


def cell(value):
    return round(float(value), 6) if isinstance(value, (int, float)) else value


def same_result(gold: list[tuple], predicted: list[tuple], ordered: bool = False, exact_width: bool = False) -> bool:
    """True when predicted holds the gold columns (any order, extra columns allowed) with the same rows."""
    gold = [tuple(map(cell, r)) for r in gold]
    predicted = [tuple(map(cell, r)) for r in predicted]
    if len(gold) != len(predicted):
        return False
    if not gold:
        return True
    if exact_width and len(gold[0]) != len(predicted[0]):
        return False
    canon = (lambda rows: rows) if ordered else (lambda rows: sorted(rows, key=repr))
    options = []
    for g in range(len(gold[0])):
        wanted = canon([(r[g],) for r in gold])
        options.append([p for p in range(len(predicted[0])) if canon([(r[p],) for r in predicted]) == wanted])
    return any(len(set(pick)) == len(pick) and canon([tuple(r[p] for p in pick) for r in predicted]) == canon(gold)
               for pick in itertools.product(*options))


def execute(sql: str, workspace_id: int) -> list[tuple]:
    """Run through the app's own guard; positional rows so duplicate column names survive."""
    rows, columns, _ = app.run_query(app.validate_sql(sql), workspace_id)
    return [tuple(row[c] for c in dict.fromkeys(columns)) for row in rows]


def gold_rows(item: dict, workspace_id: int) -> list[tuple]:
    table = app.quote_ident(app.catalog(workspace_id)[0]["table_name"])
    return execute(item["sql"].replace("{t}", table), workspace_id)


def profile_for(item: dict) -> str:
    return app.detect_role_profile(item["soru"], item["alan"]) if PROFILE == "auto" else PROFILE


def generate(item: dict, workspace_id: int, mode: str) -> str | None:
    """Return SQL, or None when the mode declines to answer."""
    if mode == "demo":
        try:
            return app.demo_plan(item["soru"], workspace_id)["sql"]
        except ValueError:
            return None
    text = app.model_completion(item["soru"], app.retrieve_context(item["soru"], workspace_id), role_profile=profile_for(item))
    return None if text.strip() == "CANNOT_ANSWER" else text


def judge(item: dict, workspace_id: int, mode: str) -> dict:
    started = time.monotonic()
    sql = generate(item, workspace_id, mode)
    record = {**item, "uretilen_sql": sql, "saniye": round(time.monotonic() - started, 2)}
    if sql is None:
        return {**record, "sonuc": "red", **({"sonuc_duzeltmeli": "red"} if mode == "llm" else {})}
    if mode == "llm":
        context = app.retrieve_context(item["soru"], workspace_id)
        outcome = app.run_with_repair(item["soru"], context, sql, workspace_id, profile_for(item))
        record.update(score(item, workspace_id, outcome["first"]["sql"]), saniye=round(time.monotonic() - started, 2))
        record["duzeltme"] = outcome["repair"]
        record["sonuc_duzeltmeli"] = score(item, workspace_id, outcome["final"]["sql"])["sonuc"]
        return record
    return {**record, **score(item, workspace_id, sql)}


def score(item: dict, workspace_id: int, sql: str) -> dict:
    try:
        predicted = execute(sql, workspace_id)
    except (ValueError, sqlite3.Error) as error:
        return {"sonuc": "hata", "mesaj": str(error)}
    if item["sql"] is None:
        return {"sonuc": "yanlis"}
    is_count = bool(re.match(r"SELECT COUNT\(\*\) FROM", item["sql"]))
    ok = same_result(gold_rows(item, workspace_id), predicted, item.get("sirali", False), is_count)
    return {"sonuc": "dogru" if ok else "yanlis"}


def percent(part: int, whole: int) -> str:
    return f"%{100 * part / whole:.1f}".replace(".", ",") if whole else "–"


def report(records: list[dict], total: int, mode: str, model: str) -> str:
    answerable = [r for r in records if r["sql"]]
    unanswerable = [r for r in records if not r["sql"]]
    n = lambda rows, outcome: sum(r["sonuc"] == outcome for r in rows)
    answered = [r for r in records if r["sonuc"] in ("dogru", "yanlis")]
    lines = [f"# Ölçüm sonucu: {mode}", "",
             f"- Tarih: {datetime.now():%Y-%m-%d %H:%M}", f"- Model: {model}",
             f"- Ölçülen soru: {len(records)} / {total}" + ("" if len(records) == total else " (**eksik ölçüm, raporda kullanma**)"),
             f"- **Yürütme doğruluğu (EX): {n(answerable, 'dogru')} / {len(answerable)} ({percent(n(answerable, 'dogru'), len(answerable))})**",
             f"- Yanlış cevap: {n(records, 'yanlis')} / {len(records)} ({percent(n(records, 'yanlis'), len(records))})",
             f"- Cevap verdiğinde doğruluk: {n(answered, 'dogru')} / {len(answered)} ({percent(n(answered, 'dogru'), len(answered))})",
             f"- Yanıtlanamaz soruyu doğru reddetme: {n(unanswerable, 'red')} / {len(unanswerable)}", *repair_lines(records), "",
             "| Zorluk | Soru | Doğru | Yanlış | Red | SQL hatası |", "|---|---|---|---|---|---|"]
    for level in LEVELS:
        rows = [r for r in records if r["zorluk"] == level]
        lines.append(f"| {level} | {len(rows)} | " + " | ".join(str(n(rows, o)) for o in OUTCOMES) + " |")
    lines += ["", "Yanıtlanamaz sorularda doğru davranış reddetmektir.", "", "| No | Alan | Soru | Sonuç | Düzeltmeli | İlk SQL |", "|---|---|---|---|---|---|"]
    for r in records:
        sql = " ".join((r["uretilen_sql"] or "–").split()).replace("|", "\\|")
        lines.append(f"| {r['id']} | {r['alan']} | {r['soru']} | {r['sonuc']} | {r.get('sonuc_duzeltmeli', '–')} | {'–' if sql == '–' else '`' + sql + '`'} |")
    return "\n".join(lines) + "\n"


def repair_lines(records: list[dict]) -> list[str]:
    if not any("sonuc_duzeltmeli" in r for r in records):
        return []
    answerable = [r for r in records if r["sql"]]
    fixed = [{**r, "sonuc": r["sonuc_duzeltmeli"]} for r in records]
    n = lambda rows, outcome: sum(r["sonuc"] == outcome for r in rows)
    right = n([r for r in fixed if r["sql"]], "dogru")
    asked = [r for r in records if r.get("duzeltme")]
    return ["", "Yukarıdaki sayılar düzeltmesiz (ilk) SQL içindir. Tek adımlı öz-düzeltmeyle:", "",
            f"- **EX: {right} / {len(answerable)} ({percent(right, len(answerable))})**",
            f"- Yanlış cevap: {n(fixed, 'yanlis')} / {len(fixed)}, SQL hatası: {n(fixed, 'hata')}, red: {n(fixed, 'red')}",
            f"- Düzeltme istenen soru: {len(asked)}; kullanılan düzeltme: {sum(r['duzeltme']['applied'] for r in asked)}",
            f"- Yanlış/hatadan doğruya: {sum(r['sonuc'] != 'dogru' and r['sonuc_duzeltmeli'] == 'dogru' for r in records)}, "
            f"doğrudan yanlışa: {sum(r['sonuc'] == 'dogru' and r['sonuc_duzeltmeli'] != 'dogru' for r in records)}"]


def main():
    parser = argparse.ArgumentParser(description="Türkçe Text-to-SQL yürütme doğruluğu ölçümü")
    parser.add_argument("--mod", choices=("demo", "llm"), default="demo")
    parser.add_argument("--model", help="Gemini model kimliği")
    parser.add_argument("--bekle", type=float, default=6, help="LLM istekleri arasındaki saniye (kota için)")
    parser.add_argument("--adres", help="OpenAI uyumlu başka bir sunucu, ör. http://127.0.0.1:8199/v1")
    parser.add_argument("--es-zamanli", type=int, default=1, help="Aynı anda sorulacak soru (yalnızca yerel sunucu için)")
    parser.add_argument("--baglam", choices=("sema", "sozluk", "degerler"), default="sozluk",
                        help="Modele giden bağlam: yalnızca şema; + sütun sözlüğü (uygulamanın varsayılanı); + kategori değerleri")
    parser.add_argument("--sorular", choices=("sorular", "sorular_yeni", "sorular_bagimsiz", "sorular_bagimsiz2"), default="sorular", help="Soru seti: eval/<ad>.json")
    parser.add_argument("--profil", choices=("auto", *app.LLM_ROLE_PROMPTS), default="auto", help="LLM analiz profili; auto uygulamadaki otomatik seçimdir")
    args = parser.parse_args()
    global PROFILE
    PROFILE = args.profil
    app.CONTEXT_OPTIONS.update(notes=args.baglam != "sema", share_values=args.baglam == "degerler")
    if args.adres:  # never forward a real key found in the environment to another address
        app.MODEL_CONFIG.update({"provider": "Yerel", "api_key": "yerel", "base_url": args.adres, "model": args.model or "yerel"})
    if args.mod == "llm":
        if not app.MODEL_CONFIG["api_key"]:
            key = os.getenv("GEMINI_API_KEY") or getpass.getpass("Gemini API anahtarı (ekranda görünmez): ").strip()
            app.MODEL_CONFIG.update({"provider": "Gemini", "api_key": key, "model": "gemini-4-hydrogen",
                                     "base_url": "https://generativelanguage.googleapis.com/v1beta/openai"})
        if args.model:
            app.MODEL_CONFIG["model"] = args.model
    model = app.MODEL_CONFIG["model"] if args.mod == "llm" else "yok (kural tabanlı)"
    questions, records, stopped = load_questions(args.sorular), [], None
    with tempfile.TemporaryDirectory() as folder:
        app.DB = Path(folder) / "olcum.sqlite3"
        app.initialize_db()
        ids = {w["name"]: w["id"] for w in app.workspaces()}
        def ask(index):
            if index and args.mod == "llm" and not args.adres:
                time.sleep(args.bekle)
            return judge(questions[index], ids[questions[index]["alan"]], args.mod)
        with ThreadPoolExecutor(args.es_zamanli if args.adres else 1) as pool:
            jobs = [pool.submit(ask, index) for index in range(len(questions))]
            for item, job in zip(questions, jobs):
                try:
                    records.append(job.result())
                except (RuntimeError, ValueError) as error:  # network, quota or key problem: not the model's answer
                    stopped = str(error)
                    pool.shutdown(wait=False, cancel_futures=True)
                    break
                print(f"{item['id']:16} {records[-1]['sonuc']:7} {records[-1].get('sonuc_duzeltmeli', '')}", flush=True)
    if stopped:
        print("\nÖlçüm durdu:", stopped)
    if not records:
        return 1
    folder = HERE / "sonuclar"
    folder.mkdir(exist_ok=True)
    name = args.mod if args.mod == "demo" else "llm-" + re.sub(r"[^A-Za-z0-9.-]+", "_", model)
    if args.mod == "llm":
        name += "-" + args.baglam
        model += {"sema": " (bağlam: yalnızca şema)", "sozluk": " (bağlam: şema + sütun sözlüğü)", "degerler": " (bağlam: şema + sütun sözlüğü + kategori değerleri)"}[args.baglam]
    name += args.sorular.removeprefix("sorular").replace("_", "-")
    if args.mod == "llm" and PROFILE != "auto":
        name += "-profil-" + PROFILE
        model += f" (sabit profil: {PROFILE})"
    name += "-eksik" if stopped else ""
    text = report(records, len(questions), args.mod, model)
    (folder / f"{name}.md").write_text(text, encoding="utf-8")
    (folder / f"{name}.json").write_text(json.dumps(records, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\n" + text.split("\n| No |")[0])
    print(f"Kaydedildi: eval/sonuclar/{name}.md")
    return 1 if stopped else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
