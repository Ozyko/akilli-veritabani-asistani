"""Small, offline regression checks for the VeriAsistani demo pipeline."""
import sys
import tempfile
import unittest
import json
from io import BytesIO
import threading
import urllib.request
from unittest.mock import MagicMock, patch
from http.server import ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import app


class AssistantTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.previous_db = app.DB
        self.previous_config = dict(app.MODEL_CONFIG)
        app.DB = Path(self.tmp.name) / "test.sqlite3"
        app.MODEL_CONFIG.update({"provider": "Demo", "api_key": "", "model": "gemini-4-hydrogen"})
        app.initialize_db()
        self.workspace_ids = {w["name"]: w["id"] for w in app.workspaces()}

    def tearDown(self):
        app.DB = self.previous_db
        app.MODEL_CONFIG.clear()
        app.MODEL_CONFIG.update(self.previous_config)
        self.tmp.cleanup()

    def test_turkish_student_count_and_seven_stage_audit(self):
        result = app.process("Kaç öğrenci var?", self.workspace_ids["Öğrenciler"])
        self.assertEqual(result["rows"][0]["kayit_sayisi"], 6)
        self.assertEqual(result["audit"]["workflow_stages"], 7)
        self.assertEqual(result["mode"], "DEMO · sınırlı şablonlar")

    def test_role_profiles_are_recorded_and_validated(self):
        result = app.process("Kaç öğrenci var?", self.workspace_ids["Öğrenciler"], "business")
        self.assertEqual(result["role_profile"], "business")
        self.assertEqual(result["audit"]["role_profile"], "business")
        with self.assertRaisesRegex(ValueError, "profili"):
            app.process("Kaç öğrenci var?", self.workspace_ids["Öğrenciler"], "unknown")

    def test_model_completion_handles_empty_and_non_json_bodies(self):
        for body, message in ((b"", "boş yanıt"), (b"<html>not json</html>", "JSON olmayan")):
            response = MagicMock()
            response.__enter__.return_value.read.return_value = body
            with patch.object(app.urllib.request, "urlopen", return_value=response):
                with self.subTest(body=body), self.assertRaisesRegex(RuntimeError, message):
                    app.model_completion("hello", [], key="fake-test-key", model="gemini-4-hydrogen")

    def test_busy_model_shows_googles_reason_from_a_list_body(self):
        payload=BytesIO(b'[{"error":{"code":503,"message":"high demand"}}]')
        error=app.HTTPError("https://example.invalid",503,"busy",{},payload)
        with patch.object(app.urllib.request,"urlopen",side_effect=error), self.assertRaisesRegex(RuntimeError,"yoğun.*high demand"):
            app.model_completion("soru",["Tablo: t"],key="k",model="m",base="https://example.invalid")

    def test_gemini_429_is_clear_and_never_retried(self):
        payload=BytesIO(b'{"error":{"message":"quota exhausted","status":"RESOURCE_EXHAUSTED"}}')
        error=app.HTTPError("https://example.invalid",429,"quota",{},payload)
        with patch.object(app.urllib.request,"urlopen",side_effect=error) as request:
            with self.assertRaisesRegex(RuntimeError,"otomatik tekrar yapılmadı"):
                app.model_completion("hello",[],key="fake-test-key",model="gemini-3.8-flash")
        self.assertEqual(request.call_count,1)

    def test_query_history_can_show_snapshot_and_rerun(self):
        wid=self.workspace_ids["Öğrenciler"]
        result=app.process("Kaç öğrenci var?",wid,"business")
        history_id=app.save_query_history(result,wid)
        history=app.list_query_history()
        self.assertEqual(history[0]["question"],"Kaç öğrenci var?")
        self.assertEqual(history[0]["role_profile"],"business")
        self.assertEqual(app.get_query_history(history_id)["rows"],result["rows"])

    def test_restarting_does_not_move_user_data_between_workspaces(self):
        wid=self.workspace_ids["Öğrenciler"]
        app.import_csv("Kişisel deneme","", "value\n1\n",wid)
        app.initialize_db()
        self.assertTrue(any(item["label"]=="Kişisel deneme" for item in app.catalog(wid)))

    def test_english_student_question(self):
        result = app.process("How many students?", self.workspace_ids["Öğrenciler"])
        self.assertEqual(result["rows"][0]["kayit_sayisi"], 6)

    def test_all_ten_seeded_topic_workspaces(self):
        self.assertEqual(len(app.workspaces()), 10)
        for name in ("İklim", "Sinema", "Spor", "Finans", "Kütüphane", "Etkinlikler", "Lojistik"):
            wid = self.workspace_ids[name]
            self.assertEqual(len(app.catalog(wid)), 1, name)
            self.assertEqual(app.process("Kaç kayıt var?", wid)["rows"][0]["kayit_sayisi"], 4, name)
        climate = app.process("Bölgelere göre ortalama sıcaklık", self.workspace_ids["İklim"])
        self.assertTrue(all("avg_temperature_c" in row for row in climate["rows"]))
        events = app.process("Etkinlik türlerine göre katılımcı toplamı", self.workspace_ids["Etkinlikler"])
        self.assertTrue(all("sum_attendees" in row for row in events["rows"]))

    def test_topic_quick_prompts_all_execute(self):
        examples = {
            "İklim": ["How many observations?", "Average temperature by region", "Total rainfall", "Show records for Mombasa"],
            "Sinema": ["How many films?", "Count films by genre", "Total box office revenue", "Sort films by tickets sold"],
            "Spor": ["How many teams?", "Count teams by league", "What are the total points?", "Sort teams by points"],
            "Finans": ["How many records?", "What is total revenue?", "Total revenue by month", "List revenue and expenses"],
            "Kütüphane": ["How many books?", "Count books by genre", "Total copies", "Sort books by rating"],
            "Etkinlikler": ["How many events?", "Total attendees", "Total attendees by event type", "List event records"],
            "Lojistik": ["How many shipments?", "Average delivery days by carrier", "Total distance", "Show delayed shipments"],
        }
        for name, questions in examples.items():
            for question in questions:
                with self.subTest(workspace=name, question=question):
                    result = app.process(question, self.workspace_ids[name])
                    self.assertEqual(result["mode"], "DEMO · sınırlı şablonlar")
                    self.assertTrue(result["sql"].startswith("SELECT "))

    def test_column_sort_and_filter(self):
        students = app.process("Öğrencileri not ortalamasına göre sırala", self.workspace_ids["Öğrenciler"])
        gpas = [row["gpa"] for row in students["rows"]]
        self.assertEqual(gpas, sorted(gpas))
        filtered = app.process("Ankara şehrindeki öğrencileri göster", self.workspace_ids["Öğrenciler"])
        self.assertEqual(len(filtered["rows"]), 2)

    def test_sales_aggregate_and_car_sort(self):
        sales = app.process("Toplam gelir nedir?", self.workspace_ids["Satışlar"])
        self.assertEqual(sales["rows"][0]["sum_revenue"], 147000)
        cars = app.process("Arabaları modellere göre sırala", self.workspace_ids["Araçlar"])
        self.assertEqual([r["model"] for r in cars["rows"]], sorted(r["model"] for r in cars["rows"]))

    def test_grouped_counts_and_sums(self):
        students = app.process("Count students by department", self.workspace_ids["Öğrenciler"])
        self.assertEqual(sum(row["kayit_sayisi"] for row in students["rows"]), 6)
        self.assertEqual(len(students["rows"]), 4)
        sales = app.process("Total revenue by region", self.workspace_ids["Satışlar"])
        self.assertEqual(sum(row["sum_revenue"] for row in sales["rows"]), 147000)
        cars = app.process("Average car price by brand", self.workspace_ids["Araçlar"])
        self.assertEqual(len(cars["rows"]), 8)
        self.assertTrue(all("avg_price" in row for row in cars["rows"]))

    def test_unanswerable_demo_question_is_not_silently_mapped(self):
        with self.assertRaisesRegex(ValueError, "güvenle çözümlenemedi"):
            app.process("Fransa'nın başkenti neresi?", self.workspace_ids["Öğrenciler"])

    def test_sql_guard_blocks_writes_and_caps_rows(self):
        with self.assertRaises(ValueError):
            app.validate_sql("DELETE FROM _dataset_catalog")
        with self.assertRaises(ValueError):
            app.validate_sql("SELECT 1; DROP TABLE _dataset_catalog")
        with self.assertRaises(ValueError):
            app.validate_sql("WITH a AS (SELECT 1) DELETE FROM _dataset_catalog")
        table = app.import_csv("Uzun", "", "n\n" + "\n".join(map(str, range(250))), self.workspace_ids["Spor"])["table_name"]
        rows, _, truncated = app.run_query(app.validate_sql(f'SELECT * FROM "{table}" LIMIT 9000'), self.workspace_ids["Spor"])
        self.assertEqual(len(rows), 100)
        self.assertTrue(truncated)

    def test_subquery_limit_is_not_rewritten(self):
        sql = "SELECT AVG(x) FROM (SELECT x FROM t LIMIT 2000)"
        self.assertEqual(app.validate_sql(sql), sql)

    def test_cte_is_allowed_but_stays_inside_the_workspace(self):
        wid = self.workspace_ids["Öğrenciler"]
        table = app.catalog(wid)[0]["table_name"]
        sql = app.validate_sql(f'WITH a AS (SELECT city, COUNT(*) AS n FROM "{table}" GROUP BY city) SELECT * FROM a')
        self.assertEqual(sum(row["n"] for row in app.run_query(sql, wid)[0]), 6)
        with self.assertRaises(Exception):
            app.run_query("WITH a AS (SELECT * FROM _workspaces) SELECT * FROM a", wid)

    def test_100k_rows_group_by_subquery_and_timeout(self):
        wid = app.create_workspace("Büyük veri")["id"]
        contents = "sehir,deger\n" + "\n".join(f"S{i % 50},{i}" for i in range(100_000))
        table = app.import_csv("Büyük", "", contents, wid)["table_name"]
        rows, _, truncated = app.run_query(f'SELECT sehir, SUM(deger) AS t FROM "{table}" GROUP BY sehir', wid)
        self.assertEqual((len(rows), sum(r["t"] for r in rows), truncated), (50, sum(range(100_000)), False))
        inner = app.validate_sql(f'SELECT COUNT(*) AS n FROM (SELECT deger FROM "{table}" LIMIT 2000)')
        self.assertEqual(app.run_query(inner, wid)[0][0]["n"], 2000)
        with patch.object(app, "QUERY_TIMEOUT_SECONDS", 0.05), self.assertRaisesRegex(ValueError, "süre sınırını"):
            app.run_query(f'SELECT COUNT(*) FROM "{table}" a, "{table}" b WHERE a.deger < b.deger', wid)

    def test_turkish_headers_keep_dotless_i(self):
        wid = app.create_workspace("Başlıklar")["id"]
        app.import_csv("Kişiler", "", "Adı,Yaşı,Sınıf\nEda,20,2\nCan,30,3\n", wid)
        self.assertEqual([c["name"] for c in app.all_schemas(wid)[0]["columns"]], ["adi", "yasi", "sinif"])

    def test_workspace_scope_is_enforced_by_sqlite_authorizer(self):
        table = app.catalog(self.workspace_ids["Araçlar"])[0]["table_name"]
        with self.assertRaises(Exception):
            app.run_query(f'SELECT * FROM "{table}"', self.workspace_ids["Öğrenciler"])

    def test_import_creates_a_separate_source(self):
        wid = app.create_workspace("Deneme", "test alanı")["id"]
        result = app.import_csv("Deneme verisi", "test", "code,value\nA,3\nB,7\n", wid)
        self.assertEqual(result["rows"], 2)
        query = app.process("Kaç kayıt var?", wid)
        self.assertEqual(query["rows"][0]["kayit_sayisi"], 2)

    def test_multiple_topics_and_multiple_sources_stay_scoped(self):
        wid = app.create_workspace("Karışık deneme", "İki farklı konu kaynağı")["id"]
        students = (ROOT / "sample_students.csv").read_text(encoding="utf-8-sig")
        cars = (ROOT / "sample_cars.csv").read_text(encoding="utf-8-sig")
        app.import_csv("Öğrenciler", "Bölüm ve notlar", students, wid)
        app.import_csv("Araçlar", "Marka ve fiyatlar", cars, wid)
        self.assertEqual(len(app.catalog(wid)), 2)
        student_result = app.process("Öğrencileri listele", wid)
        self.assertIn("student_id", student_result["columns"])
        self.assertEqual(len(student_result["rows"]), 6)
        car_result = app.process("Arabaları listele", wid)
        self.assertIn("car_id", car_result["columns"])
        self.assertEqual(len(car_result["rows"]), 8)
        with self.assertRaises(Exception):
            app.run_query(student_result["sql"], self.workspace_ids["Araçlar"])

    def test_duplicate_workspace_and_gemini_validation(self):
        with self.assertRaisesRegex(ValueError, "zaten kullanılıyor"):
            app.create_workspace("öğrenciler")
        with self.assertRaisesRegex(ValueError, "API anahtarı"):
            app.configure_gemini("short", "gemini-3.8-flash")
        with self.assertRaisesRegex(ValueError, "Model adı"):
            app.configure_gemini("not-a-real-key-but-long-enough", "invalid model")

    def test_http_page_and_query_api(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        base = f"http://127.0.0.1:{server.server_address[1]}"
        post = lambda path, body: urllib.request.urlopen(
            urllib.request.Request(base + path, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"}, method="POST"), timeout=3
        )
        try:
            with urllib.request.urlopen(base + "/", timeout=3) as response:
                self.assertEqual(response.status, 200)
                page = response.read()
                self.assertIn("VeriAsistanı".encode(), page)
                self.assertIn("İşlem adımları".encode(), page)
                self.assertRegex(page.decode(), r"(?s)\}else\{.{0,700}\n  loadWorkspaces\(\)")  # the page must load its data on open
            with urllib.request.urlopen(base + "/api/workspaces", timeout=3) as response:
                self.assertEqual(len(json.loads(response.read())["workspaces"]), 10)
            with urllib.request.urlopen(base + "/api/settings", timeout=3) as response:
                self.assertFalse(json.loads(response.read())["configured"])
            for sample in ("sample_climate.csv", "sample_cinema.csv", "sample_sports.csv", "sample_finance.csv", "sample_library.csv", "sample_events.csv", "sample_logistics.csv"):
                with urllib.request.urlopen(base + "/samples/" + sample, timeout=3) as response:
                    self.assertEqual(response.status, 200)
                    self.assertIn(b",", response.read())
            with post("/api/query", {"question": "How many students?", "workspace_id": self.workspace_ids["Öğrenciler"]}) as response:
                result = json.loads(response.read())
                self.assertEqual(response.status, 200)
                self.assertEqual(result["rows"][0]["kayit_sayisi"], 6)
                self.assertEqual(len(result["workflow"]), 7)
                history_id=result["history_id"]
            with urllib.request.urlopen(base+"/api/history",timeout=3) as response:
                self.assertEqual(json.loads(response.read())["history"][0]["id"],history_id)
            with urllib.request.urlopen(base+f"/api/history/{history_id}",timeout=3) as response:
                self.assertEqual(json.loads(response.read())["result"]["rows"][0]["kayit_sayisi"],6)
            with post("/api/workspaces", {"name": "HTTP sample", "description": "API flow"}) as response:
                wid = json.loads(response.read())["id"]
                self.assertEqual(response.status, 201)
            with post("/api/import", {"workspace_id": wid, "label": "Tiny", "description": "test", "content": "name,value\nA,4\nB,9\n"}) as response:
                source = json.loads(response.read())
                self.assertEqual(response.status, 201)
                self.assertEqual(source["rows"], 2)
            with post("/api/query", {"question": "How many records?", "workspace_id": wid}) as response:
                self.assertEqual(json.loads(response.read())["rows"][0]["kayit_sayisi"], 2)
            with post("/api/delete", {"table_name": source["table_name"]}) as response:
                self.assertTrue(json.loads(response.read())["deleted"])
            with post("/api/settings/disconnect", {}) as response:
                self.assertFalse(json.loads(response.read())["connected"])
        finally:
            server.shutdown()
            server.server_close()
            worker.join(timeout=3)


class ColumnTypeTests(unittest.TestCase):
    def test_numbers_are_recognised_without_changing_ambiguous_values(self):
        for values, delimiter, kind, first in [
            (["12,5", "45", "8"], ";", "REAL", "12.5"), (["1.250,50", "900"], ";", "REAL", "1250.50"),
            (["12.5", "45"], ",", "REAL", "12.5"), (["1", "20"], ",", "INTEGER", "1"),
            (["05321234567", "05421234567"], ",", "TEXT", "05321234567"), (["1,250", "2,300"], ";", "TEXT", "1,250"),
            (["1.250", "2.300"], ";", "TEXT", "1.250"), (["12,5", "yok"], ";", "TEXT", "12,5"),
        ]:
            with self.subTest(values=values):
                found, convert = app.column_type(values, delimiter)
                self.assertEqual((found, convert(values[0]) if convert else values[0]), (kind, first))


if __name__ == "__main__":
    unittest.main()
