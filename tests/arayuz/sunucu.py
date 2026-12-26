"""Uygulamayı geçici bir veritabanı ve boş anahtarla test kapısında açar (dene.mjs başlatır)."""
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import app

app.DB = Path(tempfile.mkdtemp()) / "arayuz.sqlite3"
app.MODEL_CONFIG["api_key"] = ""
app.initialize_db()
app.ThreadingHTTPServer(("127.0.0.1", 8139), app.Handler).serve_forever()
