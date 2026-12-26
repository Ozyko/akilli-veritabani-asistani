"""Self-correction step and database design drafts, tested with fake model answers."""
import json
import sys
import tempfile
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path
import threading
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import app
import schema_design


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.patches = [patch.object(app, "DB", Path(self.tmp.name) / "t.sqlite3"), patch.dict(app.MODEL_CONFIG, {"api_key": ""})]
        for p in self.patches:
            p.start()
        app.initialize_db()
        self.wid = next(w["id"] for w in app.workspaces() if w["name"] == "Öğrenciler")
        self.table = app.catalog(self.wid)[0]["table_name"]

    def tearDown(self):
        for p in reversed(self.patches):
            p.stop()
        self.tmp.cleanup()


class SelfCorrectionTests(Base):
    def ask(self, *answers):
        with patch.dict(app.MODEL_CONFIG, {"api_key": "fake"}), patch.object(app, "model_completion", side_effect=answers) as model:
            result = app.process("İzmir'deki öğrenciler", self.wid)
        return result, model

    def test_good_sql_needs_one_call(self):
        result, model = self.ask(f'SELECT name FROM "{self.table}"')
        self.assertEqual((model.call_count, result["repair"], result["count"]), (1, None, 6))

    def test_error_is_sent_back_and_repaired(self):
        result, model = self.ask(f'SELECT isim FROM "{self.table}"', f'SELECT name FROM "{self.table}" WHERE city=\'Izmir\'')
        self.assertIn("no such column: isim", model.call_args.args[0])
        self.assertEqual(result["rows"], [{"name": "Zeynep Kaya"}])
        self.assertTrue(result["repair"]["applied"])
        self.assertEqual(len(result["workflow"]), 8)

    def test_empty_result_is_retried_but_never_worsened(self):
        empty = f'SELECT name FROM "{self.table}" WHERE city=\'İzmir\''
        result, _ = self.ask(empty, f'SELECT name FROM "{self.table}" WHERE city=\'Izmir\'')
        self.assertEqual((result["count"], result["repair"]["reason"]), (1, "empty"))
        for bad in ("CANNOT_ANSWER", "SELECT yok FROM x", empty):
            with self.subTest(bad=bad):
                result, model = self.ask(empty, bad)
                self.assertEqual((result["count"], result["repair"]["applied"], model.call_count), (0, False, 2))

    def test_second_failure_is_reported_and_writes_stay_blocked(self):
        with self.assertRaisesRegex(ValueError, "düzeltme denemesi de"):
            self.ask("SELECT yok FROM x", f'DROP TABLE "{self.table}"')
        self.assertEqual(len(app.run_query(f'SELECT * FROM "{self.table}"', self.wid)[0]), 6)

    def test_fenced_sql_is_cleaned(self):
        self.assertEqual(app.clean_sql("İşte:\n```sql\nSELECT 1;\n```"), "SELECT 1;")
        self.assertEqual(app.clean_sql("sql\nSELECT 1"), "SELECT 1")
        self.assertEqual(app.clean_sql("```sqlite\nSELECT 1\n```"), "SELECT 1")


class DesignTests(Base):
    def test_every_template_passes_the_sandbox(self):
        for template in schema_design.TEMPLATES:
            with self.subTest(template["title"]):
                result = schema_design.draft(template, "ŞABLON")
                self.assertTrue(all(c["ok"] for c in result["checks"]), result["checks"])
                self.assertEqual(len(result["checks"]), 4)

    def test_description_selects_a_template_or_is_refused(self):
        self.assertEqual(app.draft_design("Klinikte hasta ve randevu takibi")["design"]["title"], "Klinik hasta takip sistemi")
        self.assertEqual(app.draft_design("Öğrencilerin derslerini tutacağım")["design"]["title"], "Öğrenci bilgi sistemi")
        with self.assertRaisesRegex(ValueError, "şablon"):
            app.draft_design("Uzay istasyonu telemetrisi")

    def test_approved_design_becomes_empty_tables(self):
        design = app.draft_design("kütüphane kitap ödünç")["design"]
        made = app.apply_design(design, "Kütüphanem")
        self.assertEqual(len(app.all_schemas(made["id"])), 5)
        self.assertEqual(app.process("Kaç üye var uyeler?", made["id"])["rows"][0]["kayit_sayisi"], 0)
        app.apply_design(design, "İkinci kütüphane")  # same table names must not collide
        with self.assertRaisesRegex(ValueError, "zaten kullanılıyor"):
            app.apply_design(design, "Kütüphanem")
        app.move_to_trash("workspace", made["id"])
        app.purge_from_trash("workspace", made["id"])

    def test_unsafe_or_broken_designs_are_rejected(self):
        column = {"name": "ad", "type": "TEXT"}
        bad = [{}, {"tables": []}, {"tables": [{"name": "a", "columns": [{"name": "x", "type": "TEXT); DROP TABLE y"}]}]},
               {"tables": [{"name": "1", "columns": [column]}]}, {"tables": [{"name": "a", "columns": [column, column]}]},
               {"tables": [{"name": "a", "columns": [{"name": "b_id", "references": "b"}]}]},
               {"tables": [{"name": "a", "columns": [{"name": "b_id", "references": "b"}]}, {"name": "b", "columns": [{"name": "a_id", "references": "a"}]}]}]
        for design in bad:
            with self.subTest(design=design), self.assertRaises(ValueError):
                schema_design.clean(design)
        safe = schema_design.clean({"tables": [{"name": 'x"; DROP TABLE y', "columns": [column]}]})
        self.assertEqual(safe["tables"][0]["name"], "x_drop_table_y")

    def test_model_design_gets_one_correction(self):
        good = json.dumps({"title": "Spor salonu", "tables": [{"name": "uyeler", "columns": [{"name": "ad", "type": "TEXT", "required": True}]},
                          {"name": "olcumler", "columns": [{"name": "uyeler_id", "type": "INTEGER", "references": "uyeler"}, {"name": "kilo", "type": "REAL"}]}]})
        with patch.dict(app.MODEL_CONFIG, {"api_key": "fake"}), patch.object(app, "model_completion", side_effect=["bozuk", f"```json\n{good}\n```"]):
            result = app.draft_design("Spor salonu üyeleri ve ölçümleri")
        self.assertEqual(result["mode"], "LLM · düzeltilmiş")
        self.assertTrue(all(c["ok"] for c in result["checks"]))


class DictionaryAndVerifiedTests(Base):
    def test_notes_reach_the_context_and_user_edits_survive_restart(self):
        self.assertIn("0–4 ölçeğinde", app.retrieve_context("not", self.wid)[0])
        app.save_column_note(self.table, "gpa", "")
        app.initialize_db()
        self.assertNotIn("0–4", app.retrieve_context("not", self.wid)[0])
        with self.assertRaises(ValueError):
            app.save_column_note(self.table, "yok", "x")
        with self.assertRaises(ValueError):
            app.save_column_note("_workspaces", "name", "x")

    def test_values_are_shared_only_after_opt_in_and_never_names(self):
        self.assertNotIn("Istanbul", app.retrieve_context("şehir", self.wid)[0])
        with patch.dict(app.CONTEXT_OPTIONS, {"share_values": True}):
            text = app.retrieve_context("şehir", self.wid)[0]
        self.assertIn("Istanbul", text)
        self.assertNotIn("Zeynep", text)

    def test_verified_pair_becomes_an_example_in_its_workspace_only(self):
        app.save_verified("İzmirli öğrenciler", f"SELECT name FROM {self.table} WHERE city='Izmir'", self.wid)
        self.assertIn("doğruladığı örnek", app.retrieve_context("izmirli öğrenciler kimler", self.wid)[-1])
        other = next(w["id"] for w in app.workspaces() if w["name"] == "Spor")
        self.assertFalse(any("doğruladığı" in c for c in app.retrieve_context("izmirli öğrenciler", other)))
        with self.assertRaises(ValueError):
            app.save_verified("kötü", f"DELETE FROM {self.table}", self.wid)
        app.delete_verified(app.verified_queries(self.wid)[0]["id"])
        self.assertEqual(app.verified_queries(self.wid), [])

    def test_filter_on_a_missing_value_is_flagged(self):
        flagged = app.run_manual(f"SELECT name FROM {self.table} WHERE city = 'İzmir'", "", self.wid)["warnings"]
        self.assertEqual((flagged[0]["column"], flagged[0]["value"]), ("city", "İzmir"))
        self.assertIn("Izmir", flagged[0]["known"])
        for good in ("city='Izmir'", "\"city\" IN ('Izmir', 'Ankara')", "gpa>3", "name LIKE '%a%'"):
            with self.subTest(good):
                self.assertEqual(app.run_manual(f"SELECT name FROM {self.table} WHERE {good}", "", self.wid)["warnings"], [])
        self.assertEqual(len(app.filter_warnings(f"SELECT 1 FROM {self.table} WHERE city NOT IN ('Izmir','Yok') AND department<>'Tıp'", self.wid)), 2)

    def test_edited_sql_has_the_same_limits(self):
        self.assertEqual(app.run_manual(f"SELECT COUNT(*) AS n FROM {self.table}", "say", self.wid)["rows"], [{"n": 6}])
        spor = app.catalog(next(w["id"] for w in app.workspaces() if w["name"] == "Spor"))[0]["table_name"]
        for sql in (f"DROP TABLE {self.table}", "SELECT * FROM _workspaces", f"SELECT * FROM {spor}", "SELECT 1; SELECT 2"):
            with self.subTest(sql), self.assertRaises((ValueError, app.sqlite3.Error)):
                app.run_manual(sql, "", self.wid)


class RequestOriginTests(Base):
    def test_other_websites_cannot_call_the_local_api(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{server.server_address[1]}"
        def status(headers):
            try:
                return urllib.request.urlopen(urllib.request.Request(base + "/api/workspaces", headers=headers), timeout=5).status
            except urllib.error.HTTPError as error:
                return error.code
        try:
            self.assertEqual(status({}), 200)
            self.assertEqual(status({"Origin": base}), 200)
            self.assertEqual(status({"Origin": "https://kotu.example"}), 403)
            self.assertEqual(status({"Host": "kotu.example"}), 403)
        finally:
            server.shutdown()
            server.server_close()


if __name__ == "__main__":
    unittest.main()
