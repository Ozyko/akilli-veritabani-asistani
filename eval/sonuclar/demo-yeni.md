# Ölçüm sonucu: demo

- Tarih: 2026-12-26 03:57
- Model: yok (kural tabanlı)
- Ölçülen soru: 30 / 30
- **Yürütme doğruluğu (EX): 26 / 26 (%100,0)**
- Yanlış cevap: 0 / 30 (%0,0)
- Cevap verdiğinde doğruluk: 26 / 26 (%100,0)
- Yanıtlanamaz soruyu doğru reddetme: 4 / 4

| Zorluk | Soru | Doğru | Yanlış | Red | SQL hatası |
|---|---|---|---|---|---|
| kolay | 8 | 8 | 0 | 0 | 0 |
| orta | 8 | 8 | 0 | 0 | 0 |
| zor | 10 | 10 | 0 | 0 | 0 |
| yanitlanamaz | 4 | 0 | 0 | 4 | 0 |

Yanıtlanamaz sorularda doğru davranış reddetmektir.

| No | Alan | Soru | Sonuç | Düzeltmeli | İlk SQL |
|---|---|---|---|---|---|
| yeni-kolay-01 | Öğrenciler | Bursa'da oturan öğrenciler | dogru | – | `SELECT * FROM "dataset_ornek_ogrenciler_verisi" WHERE "city" = 'Bursa'` |
| yeni-kolay-02 | Araçlar | En eski aracın model yılı kaç? | dogru | – | `SELECT "model", "year" FROM "dataset_ornek_araclar_verisi" WHERE "year" = (SELECT MIN("year") FROM "dataset_ornek_araclar_verisi")` |
| yeni-kolay-03 | Spor | En düşük puan kaç? | dogru | – | `SELECT MIN("points") AS "min_points" FROM "dataset_ornek_spor_verisi"` |
| yeni-kolay-04 | Lojistik | Anadolu Kargo şirketinin gönderilerini göster | dogru | – | `SELECT * FROM "dataset_ornek_lojistik_verisi" WHERE "carrier" = 'Anadolu Kargo'` |
| yeni-kolay-05 | Etkinlikler | Atölye türündeki etkinlikleri göster | dogru | – | `SELECT * FROM "dataset_ornek_etkinlikler_verisi" WHERE "event_type" = 'Workshop'` |
| yeni-kolay-06 | Finans | Ortalama aylık gelir nedir? | dogru | – | `SELECT AVG("revenue") AS "avg_revenue" FROM "dataset_ornek_finans_verisi"` |
| yeni-kolay-07 | İklim | Kaç şehrin verisi var? | dogru | – | `SELECT COUNT(DISTINCT "city") AS "farkli_city" FROM "dataset_ornek_iklim_verisi"` |
| yeni-kolay-08 | Kütüphane | Tarih türündeki kitaplar hangileri? | dogru | – | `SELECT * FROM "dataset_ornek_kutuphane_verisi" WHERE "genre" = 'History'` |
| yeni-orta-01 | Satışlar | Geliri 10000 ile 20000 arasında olan siparişleri göster | dogru | – | `SELECT * FROM "dataset_ornek_satislar_verisi" WHERE "revenue" BETWEEN 10000 AND 20000` |
| yeni-orta-02 | Araçlar | En yeni 3 aracın modeli ve yılı nedir? | dogru | – | `SELECT "model", "year" FROM "dataset_ornek_araclar_verisi" ORDER BY "year" DESC LIMIT 3` |
| yeni-orta-03 | İklim | Sıcaklığı 25 dereceden yüksek olan şehirler hangileri? | dogru | – | `SELECT "city" FROM "dataset_ornek_iklim_verisi" WHERE "temperature_c" > 25` |
| yeni-orta-04 | Spor | En az 8 galibiyeti olan takımlar hangileri? | dogru | – | `SELECT * FROM "dataset_ornek_spor_verisi" WHERE "wins" >= 8` |
| yeni-orta-05 | Etkinlikler | Etkinlik türüne göre toplam katılımcı sayısını göster | dogru | – | `SELECT "event_type", SUM("attendees") AS "sum_attendees" FROM "dataset_ornek_etkinlikler_verisi" GROUP BY "event_type" ORDER BY "sum_attendees" DESC` |
| yeni-orta-06 | Lojistik | Gönderileri teslim süresine göre kısadan uzuna sırala | dogru | – | `SELECT * FROM "dataset_ornek_lojistik_verisi" ORDER BY "delivery_days" ASC` |
| yeni-orta-07 | Öğrenciler | Hangi bölümde kaç öğrenci okuyor? | dogru | – | `SELECT "department", COUNT(*) AS "kayit_sayisi" FROM "dataset_ornek_ogrenciler_verisi" GROUP BY "department" ORDER BY "kayit_sayisi" DESC` |
| yeni-orta-08 | Kütüphane | Puanı en yüksek 2 kitabın adı ve puanı nedir? | dogru | – | `SELECT "book", "rating" FROM "dataset_ornek_kutuphane_verisi" ORDER BY "rating" DESC LIMIT 2` |
| yeni-zor-01 | Araçlar | Dizel olmayan kaç araç var? | dogru | – | `SELECT COUNT(*) AS "kayit_sayisi" FROM "dataset_ornek_araclar_verisi" WHERE "fuel" <> 'Diesel'` |
| yeni-zor-02 | Satışlar | Geliri ortalamanın altında olan siparişleri listele | dogru | – | `SELECT * FROM "dataset_ornek_satislar_verisi" WHERE "revenue" < (SELECT AVG("revenue") FROM "dataset_ornek_satislar_verisi")` |
| yeni-zor-03 | Araçlar | Birden fazla aracı olan şehirler hangileri? | dogru | – | `SELECT "city", COUNT(*) AS "kayit_sayisi" FROM "dataset_ornek_araclar_verisi" GROUP BY "city" HAVING COUNT(*) > 1 ORDER BY "city"` |
| yeni-zor-04 | Satışlar | 8 Ocak 2025'ten önceki siparişlerin toplam adedi kaç? | dogru | – | `SELECT SUM("units") AS "sum_units" FROM "dataset_ornek_satislar_verisi" WHERE "order_date" < '2025-01-08'` |
| yeni-zor-05 | Satışlar | Kategori ve bölgeye göre ortalama geliri göster | dogru | – | `SELECT "category", "region", AVG("revenue") AS "avg_revenue" FROM "dataset_ornek_satislar_verisi" GROUP BY "category", "region" ORDER BY "avg_revenue" DESC` |
| yeni-zor-06 | Satışlar | Toplamda en çok gelir getiren kategori hangisi? | dogru | – | `SELECT "category", SUM("revenue") AS "sum_revenue" FROM "dataset_ornek_satislar_verisi" GROUP BY "category" HAVING SUM("revenue") = (SELECT MAX(v) FROM (SELECT SUM("revenue") AS v FROM "dataset_ornek_satislar_verisi" GROUP BY "category"))` |
| yeni-zor-07 | Satışlar | Toplam adedi 100'ü geçen kategoriler hangileri? | dogru | – | `SELECT "category", SUM("units") AS "sum_units" FROM "dataset_ornek_satislar_verisi" GROUP BY "category" HAVING SUM("units") > 100 ORDER BY "category"` |
| yeni-zor-08 | Etkinlikler | Katılımcı başına bütçeyi hesaplayıp etkinliklerle birlikte göster | dogru | – | `SELECT "event", ("budget" * 1.0 / NULLIF("attendees", 0)) AS "budget_per_attendees" FROM "dataset_ornek_etkinlikler_verisi"` |
| yeni-zor-09 | Öğrenciler | Her bölümde notu en yüksek öğrenci kim? | dogru | – | `SELECT * FROM "dataset_ornek_ogrenciler_verisi" WHERE ("department", "gpa") IN (SELECT "department", MAX("gpa") FROM "dataset_ornek_ogrenciler_verisi" GROUP BY "department") ORDER BY "department"` |
| yeni-zor-10 | Finans | Hangi ayda kâr en yüksek? | dogru | – | `SELECT "month", ("revenue" - "expenses") AS "kar" FROM "dataset_ornek_finans_verisi" WHERE ("revenue" - "expenses") = (SELECT MAX(("revenue" - "expenses")) FROM "dataset_ornek_finans_verisi")` |
| yeni-yanitlanamaz-01 | Kütüphane | Kitapların sayfa sayısı ortalaması nedir? | red | – | – |
| yeni-yanitlanamaz-02 | Spor | Gelecek hafta hangi takım kazanır? | red | – | – |
| yeni-yanitlanamaz-03 | Finans | Personel maaşlarının toplamı ne kadar? | red | – | – |
| yeni-yanitlanamaz-04 | Etkinlikler | Etkinliklerin konuşmacıları kimler? | red | – | – |
