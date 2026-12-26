"""Expected results for keyless demo questions: answer correctly or refuse, never guess."""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import app

# (workspace, question, expected). A list is compared with the first column of the
# result in order; a single value with the only cell.
ANSWERED = [
    # Questions named in the project review
    ("Öğrenciler", "Kaç öğrenci var?", 6),
    ("Öğrenciler", "Bölümlere göre ortalama not", ["Bilgisayar Muhendisligi", "Matematik", "Elektrik Elektronik", "Endustri Muhendisligi"]),
    ("Satışlar", "Bölgelere göre toplam gelir", ["Marmara", "Ege", "İç Anadolu", "Akdeniz"]),
    ("Lojistik", "Ortalama teslim süresi kaç gün?", 3.5),
    ("Lojistik", "Geciken gönderi sayısı", 1),
    ("Sinema", "Türlere göre toplam bilet sayısı", ["Drama", "Sci-Fi", "Thriller"]),
    ("Araçlar", "2020'den sonra üretilen araçların ortalama fiyatı", 11860000 / 7),
    ("Öğrenciler", "En yüksek notu alan 3 öğrenci", [3, 1, 5]),
    ("Öğrenciler", "Notu 80'den yüksek öğrencileri listele", []),
    # Negation, dates, groups, ratios and computed profit
    ("Öğrenciler", "Ankara dışındaki öğrencileri göster", [2, 3, 5, 6]),
    ("Öğrenciler", "Show students not in Ankara", [2, 3, 5, 6]),
    ("Öğrenciler", "Ankara ve İzmir dışındaki öğrenciler", [2, 5, 6]),
    ("Öğrenciler", "Zeynep Kaya'nın notu kaç?", 3.82),
    # Found by the independent question set: these counted distinct values instead of returning the value
    ("Spor", "Anka takımının kaç galibiyeti var?", 8),
    ("İklim", "Nairobi'deki sıcaklık kaç derece?", 24),
    ("Satışlar", "Kaç adet sipariş verilmiş?", 12),
    ("Spor", "First liginde kaç galibiyet var?", 15),
    ("Spor", "Kaç galibiyet var?", 29),
    ("İklim", "Yağış miktarı 22 mm olan şehir neresidir?", ["Kisumu"]),
    ("Lojistik", "En uzun mesafeli sevkiyatın teslimat süresi kaç gündür?", ["SHP-104"]),
    ("İklim", "Ortalama sıcaklığın üzerinde olan şehirler", ["Mombasa", "Kisumu"]),
    ("Kütüphane", "Puanı 4.6 veya daha yüksek olan kitaplar nelerdir?", ["Saatleri Ayarlama Enstitusu", "Sapiens", "Dune"]),
    ("Lojistik", "En hızlı teslim edilen gönderi", ["SHP-103"]),
    ("Öğrenciler", "En çok öğrencisi olan bölüm hangisi?", ["Bilgisayar Muhendisligi"]),
    ("Öğrenciler", "Hangi şehirde en çok öğrenci var?", ["Ankara", "Istanbul"]),
    ("Öğrenciler", "Ortalama notu 3'ten yüksek bölümler", ["Bilgisayar Muhendisligi", "Matematik"]),
    ("Öğrenciler", "10. sınıf öğrencileri", [1, 6]),
    ("Araçlar", "Hibrit olmayan araçlar", [2, 3, 4, 6, 7, 8]),
    ("Araçlar", "Ankara'da olmayan hibrit araçlar", [1, 5]),
    ("Araçlar", "Araçları pahalıdan ucuza sırala", [6, 5, 7, 3, 8, 1, 2, 4]),
    ("Araçlar", "2021 ile 2023 arasında üretilen araçlar", [1, 2, 3, 6, 7, 8]),
    ("Satışlar", "Ocak ayındaki satışların toplam adedi", 303),
    ("Satışlar", "5 Ocak 2025 ile 9 Ocak 2025 arasındaki satışların toplam geliri", 44000),
    ("Satışlar", "Total revenue excluding Marmara", 94100),
    ("Satışlar", "Toplam geliri en yüksek 2 bölge", ["Marmara", "Ege"]),
    ("Satışlar", "Adet başına gelir en yüksek sipariş", [1005]),
    ("Lojistik", "Teslim edilmeyen gönderiler", ["SHP-102", "SHP-104"]),
    ("Lojistik", "Gecikmeyen gönderi sayısı", 3),
    ("İklim", "Hangi şehirde sıcaklık en yüksek", ["Mombasa"]),
    ("Finans", "Toplam kar", 367000),
    ("Finans", "En kârlı ay hangisi?", ["April"]),
    # Further questions per topic
    ("Öğrenciler", "Notu 3'ten yüksek kaç öğrenci var?", 3),
    ("Öğrenciler", "Ankara veya İzmir'deki öğrenciler", [1, 3, 4]),
    ("Öğrenciler", "Notu en düşük öğrenci kim?", [4]),
    ("Öğrenciler", "Kaç farklı şehir var?", 4),
    ("Araçlar", "Fiyatı 1,5 milyon üzerinde araçlar", [3, 5, 6, 7]),
    ("Araçlar", "En ucuz araba", [4]),
    ("Araçlar", "Elektrikli araçları listele", [6, 7]),
    ("Araçlar", "Cars after 2022", [3, 5, 6]),
    ("Satışlar", "Marmara'nın toplam geliri", 52900),
    ("Satışlar", "Ege bölgesinde elektronik geliri toplamı", 21000),
    ("Satışlar", "Toplam kaç adet satıldı", 303),
    ("Lojistik", "Teslim edilen gönderiler", ["SHP-101", "SHP-103"]),
    ("Lojistik", "Mesafesi 1000 km üzerinde olan gönderiler", ["SHP-102", "SHP-104"]),
    ("Lojistik", "En uzun mesafeli gönderi", ["SHP-104"]),
    ("Sinema", "Kaç bilet satıldı?", 6280),
    ("Sinema", "Dram filmleri", ["Kiyamet Sonrasi", "Mavi Saat"]),
    ("Sinema", "En çok bilet satan film", ["Uzay Yolculari"]),
    ("İklim", "En yüksek sıcaklık", 29),
    ("İklim", "Toplam yağış miktarı", 86),
    ("İklim", "Mombasa şehrindeki kayıtları göster", ["Mombasa"]),
    ("Spor", "En çok galibiyeti olan takım", ["Yildiz"]),
    ("Spor", "Toplam puan nedir?", 88),
    ("Finans", "Toplam gelir nedir?", 569000),
    ("Finans", "Aylara göre toplam gelir", ["April", "February", "March", "January"]),
    ("Finans", "Ortalama gider", 50500),
    ("Kütüphane", "Toplam kopya sayısı", 23),
    ("Kütüphane", "Puanı 4.6 üzerinde olan kitaplar", ["Saatleri Ayarlama Enstitusu", "Dune"]),
    ("Kütüphane", "Kaç kitap var?", 4),
    ("Etkinlikler", "Konferans sayısı", 2),
    ("Etkinlikler", "Toplam katılımcı sayısı", 805),
    ("Etkinlikler", "100'den fazla katılımcısı olan etkinlikler", ["Teknoloji Gunu", "Mezunlar Bulusmasi", "Kariyer Forumu"]),
]
REFUSED = [
    ("Öğrenciler", "Ankara'daki notu 3'ten yüksek olmayan öğrenciler"),
    ("Öğrenciler", "Notu sınıf ortalamasının üzerinde olan öğrenciler"),
    ("Öğrenciler", "Notu 3'ten yüksek olmayan öğrenciler"),
    ("Öğrenciler", "En başarılı öğrenci kim?"),
    ("Öğrenciler", "Son 3 öğrenci"),
    ("Öğrenciler", "Kız öğrenci sayısı"),
    ("Araçlar", "Fiyatı 1 milyonu geçen şehirler"),
    ("Satışlar", "35 Ocak 2025'ten sonraki satışlar"),
    ("Satışlar", "Toplam satış"),
    ("Satışlar", "Geliri 10000'i geçen bölgeler"),
    ("Satışlar", "Hangi bölgede gelir en yüksek?"),
    ("Spor", "First liginde kaç puan var?"),
    ("Sinema", "Bilet fiyatı kaç?"),
    ("Finans", "Gideri gelirinden fazla olan aylar"),
    ("Finans", "Kategorilere göre kâr"),
    ("Sinema", "Kaç film satıldı"),
    ("Spor", "Puanı en yüksek lig"),
    ("Öğrenciler", "Öğrencilerin notu kaç?"),
]


class DemoQuestionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.patches = [patch.object(app, "DB", Path(cls.tmp.name) / "demo.sqlite3"),
                       patch.dict(app.MODEL_CONFIG, {"api_key": ""})]
        for item in cls.patches:
            item.start()
        app.initialize_db()
        cls.ids = {w["name"]: w["id"] for w in app.workspaces()}

    @classmethod
    def tearDownClass(cls):
        for item in cls.patches:
            item.stop()
        cls.tmp.cleanup()

    def test_answers_match_expected_results(self):
        for workspace, question, expected in ANSWERED:
            with self.subTest(workspace=workspace, question=question):
                result = app.process(question, self.ids[workspace])
                first = [next(iter(row.values())) for row in result["rows"]]
                if isinstance(expected, list):
                    self.assertEqual(first, expected)
                else:
                    self.assertEqual(len(first), 1)
                    self.assertAlmostEqual(first[0], expected)

    def test_group_totals_use_the_requested_metric(self):
        rows = app.process("Türlere göre toplam bilet sayısı", self.ids["Sinema"])["rows"]
        self.assertEqual({r["genre"]: r["sum_tickets_sold"] for r in rows}, {"Drama": 2890, "Sci-Fi": 2410, "Thriller": 980})

    def test_two_group_columns(self):
        rows = app.process("Bölge ve kategoriye göre toplam gelir", self.ids["Satışlar"])["rows"]
        totals = {(r["region"], r["category"]): r["sum_revenue"] for r in rows}
        self.assertEqual(sum(totals.values()), 147000)
        self.assertEqual(totals["Marmara", "Ev"], 11900)

    def test_unsupported_questions_are_refused(self):
        for workspace, question in REFUSED:
            with self.subTest(workspace=workspace, question=question):
                with self.assertRaisesRegex(ValueError, "güvenle çözümlenemedi"):
                    app.process(question, self.ids[workspace])

    def test_explanation_names_filters_and_scale(self):
        explain = lambda w, q: app.process(q, self.ids[w])["explanation"]["tr"]
        self.assertIn("status = Delayed", explain("Lojistik", "Geciken gönderi sayısı"))
        self.assertIn("Filtre uygulanmadı", explain("Öğrenciler", "Kaç öğrenci var?"))
        self.assertIn("ölçeğin dışında", explain("Öğrenciler", "Notu 80'den yüksek öğrencileri listele"))

    def test_every_example_button_in_the_ui_is_answered(self):
        import ast, re
        page = (app.ROOT / "index.html").read_text(encoding="utf-8")
        keys = {"öğren": "Öğrenciler", "araç": "Araçlar", "satış": "Satışlar", "iklim": "İklim", "sinema": "Sinema", "spor": "Spor",
                "finans": "Finans", "kütüphane": "Kütüphane", "etkinlik": "Etkinlikler", "lojistik": "Lojistik"}
        found = 0
        for key, tr, en in re.findall(r"\{key:'([^']+)',tr:\['[^']*',(\[.*?\])\],en:\['[^']*',(\[.*?\])\]\}", page):
            for question in ast.literal_eval(tr) + ast.literal_eval(en):
                found += 1
                with self.subTest(question=question):
                    app.process(question, self.ids[keys[key]])
        self.assertEqual(found, 80)


if __name__ == "__main__":
    unittest.main()
