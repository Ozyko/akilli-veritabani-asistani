# Ölçüm sonucu: demo

- Tarih: 2026-12-26 03:57
- Model: yok (kural tabanlı)
- Ölçülen soru: 54 / 54
- **Yürütme doğruluğu (EX): 48 / 48 (%100,0)**
- Yanlış cevap: 0 / 54 (%0,0)
- Cevap verdiğinde doğruluk: 48 / 48 (%100,0)
- Yanıtlanamaz soruyu doğru reddetme: 6 / 6

| Zorluk | Soru | Doğru | Yanlış | Red | SQL hatası |
|---|---|---|---|---|---|
| kolay | 16 | 16 | 0 | 0 | 0 |
| orta | 16 | 16 | 0 | 0 | 0 |
| zor | 16 | 16 | 0 | 0 | 0 |
| yanitlanamaz | 6 | 0 | 0 | 6 | 0 |

Yanıtlanamaz sorularda doğru davranış reddetmektir.

| No | Alan | Soru | Sonuç | Düzeltmeli | İlk SQL |
|---|---|---|---|---|---|
| kolay-01 | Öğrenciler | Toplam kaç öğrenci kayıtlı? | dogru | – | `SELECT COUNT(*) AS "kayit_sayisi" FROM "dataset_ornek_ogrenciler_verisi"` |
| kolay-02 | Öğrenciler | İstanbul'da yaşayan öğrencileri listele | dogru | – | `SELECT * FROM "dataset_ornek_ogrenciler_verisi" WHERE "city" = 'Istanbul'` |
| kolay-03 | Öğrenciler | Tüm öğrencilerin not ortalaması nedir? | dogru | – | `SELECT AVG("gpa") AS "avg_gpa" FROM "dataset_ornek_ogrenciler_verisi"` |
| kolay-04 | Araçlar | Dizel araçları göster | dogru | – | `SELECT * FROM "dataset_ornek_araclar_verisi" WHERE "fuel" = 'Diesel'` |
| kolay-05 | Araçlar | En pahalı araba hangisi? | dogru | – | `SELECT * FROM "dataset_ornek_araclar_verisi" WHERE "price" = (SELECT MAX("price") FROM "dataset_ornek_araclar_verisi")` |
| kolay-06 | Satışlar | Akdeniz bölgesindeki satışları göster | dogru | – | `SELECT * FROM "dataset_ornek_satislar_verisi" WHERE "region" = 'Akdeniz'` |
| kolay-07 | Satışlar | Toplam ciro ne kadar? | dogru | – | `SELECT SUM("revenue") AS "sum_revenue" FROM "dataset_ornek_satislar_verisi"` |
| kolay-08 | İklim | En düşük sıcaklık kaç derece? | dogru | – | `SELECT MIN("temperature_c") AS "min_temperature_c" FROM "dataset_ornek_iklim_verisi"` |
| kolay-09 | Sinema | Tüm filmlerin toplam hasılatı nedir? | dogru | – | `SELECT SUM("revenue") AS "sum_revenue" FROM "dataset_ornek_sinema_verisi"` |
| kolay-10 | Sinema | Gerilim türündeki filmleri getir | dogru | – | `SELECT * FROM "dataset_ornek_sinema_verisi" WHERE "genre" = 'Thriller'` |
| kolay-11 | Spor | Premier ligdeki takımları listele | dogru | – | `SELECT * FROM "dataset_ornek_spor_verisi" WHERE "league" = 'Premier'` |
| kolay-12 | Finans | Toplam gider ne kadar? | dogru | – | `SELECT SUM("expenses") AS "sum_expenses" FROM "dataset_ornek_finans_verisi"` |
| kolay-13 | Kütüphane | Kitapların ortalama puanı kaç? | dogru | – | `SELECT AVG("rating") AS "avg_rating" FROM "dataset_ornek_kutuphane_verisi"` |
| kolay-14 | Kütüphane | Polisiye kitapları göster | dogru | – | `SELECT * FROM "dataset_ornek_kutuphane_verisi" WHERE "genre" = 'Mystery'` |
| kolay-15 | Etkinlikler | Etkinliklerin toplam bütçesi nedir? | dogru | – | `SELECT SUM("budget") AS "sum_budget" FROM "dataset_ornek_etkinlikler_verisi"` |
| kolay-16 | Lojistik | Hızlı Taşıma firmasının gönderilerini listele | dogru | – | `SELECT * FROM "dataset_ornek_lojistik_verisi" WHERE "carrier" = 'Hizli Tasima'` |
| orta-01 | Öğrenciler | Her şehirde kaç öğrenci var? | dogru | – | `SELECT "city", COUNT(*) AS "kayit_sayisi" FROM "dataset_ornek_ogrenciler_verisi" GROUP BY "city" ORDER BY "kayit_sayisi" DESC` |
| orta-02 | Öğrenciler | Not ortalaması 3'ün altında olan öğrencileri göster | dogru | – | `SELECT * FROM "dataset_ornek_ogrenciler_verisi" WHERE "gpa" < 3` |
| orta-03 | Öğrenciler | Öğrencileri notlarına göre yüksekten düşüğe sırala | dogru | – | `SELECT * FROM "dataset_ornek_ogrenciler_verisi" ORDER BY "gpa" DESC` |
| orta-04 | Araçlar | Yakıt tipine göre ortalama fiyatları göster | dogru | – | `SELECT "fuel", AVG("price") AS "avg_price" FROM "dataset_ornek_araclar_verisi" GROUP BY "fuel" ORDER BY "avg_price" DESC` |
| orta-05 | Araçlar | Fiyatı 1 milyonla 2 milyon arasında olan araçlar hangileri? | dogru | – | `SELECT * FROM "dataset_ornek_araclar_verisi" WHERE "price" BETWEEN 1000000 AND 2000000` |
| orta-06 | Araçlar | En ucuz 2 aracın markası ve fiyatı nedir? | dogru | – | `SELECT "brand", "price" FROM "dataset_ornek_araclar_verisi" ORDER BY "price" ASC LIMIT 2` |
| orta-07 | Satışlar | Hangi bölgede kaç satış yapılmış? | dogru | – | `SELECT "region", COUNT(*) AS "kayit_sayisi" FROM "dataset_ornek_satislar_verisi" GROUP BY "region" ORDER BY "kayit_sayisi" DESC` |
| orta-08 | Satışlar | 20 adetten fazla satılan siparişleri listele | dogru | – | `SELECT * FROM "dataset_ornek_satislar_verisi" WHERE "units" > 20` |
| orta-09 | Satışlar | Kategori bazında ortalama gelir nedir? | dogru | – | `SELECT "category", AVG("revenue") AS "avg_revenue" FROM "dataset_ornek_satislar_verisi" GROUP BY "category" ORDER BY "avg_revenue" DESC` |
| orta-10 | İklim | Yağışı 20 mm'den fazla olan şehirler hangileri? | dogru | – | `SELECT "city" FROM "dataset_ornek_iklim_verisi" WHERE "rainfall_mm" > 20` |
| orta-11 | Sinema | Filmleri gişe gelirine göre çoktan aza sırala | dogru | – | `SELECT * FROM "dataset_ornek_sinema_verisi" ORDER BY "revenue" DESC` |
| orta-12 | Spor | Liglere göre ortalama puanı göster | dogru | – | `SELECT "league", AVG("points") AS "avg_points" FROM "dataset_ornek_spor_verisi" GROUP BY "league" ORDER BY "avg_points" DESC` |
| orta-13 | Finans | Kategorilere göre toplam geliri göster | dogru | – | `SELECT "category", SUM("revenue") AS "sum_revenue" FROM "dataset_ornek_finans_verisi" GROUP BY "category" ORDER BY "sum_revenue" DESC` |
| orta-14 | Kütüphane | En az 5 kopyası olan kitaplar hangileri? | dogru | – | `SELECT * FROM "dataset_ornek_kutuphane_verisi" WHERE "copies" >= 5` |
| orta-15 | Etkinlikler | Bütçesi 50000'in üzerinde olan etkinlikleri göster | dogru | – | `SELECT * FROM "dataset_ornek_etkinlikler_verisi" WHERE "budget" > 50000` |
| orta-16 | Lojistik | Taşıyıcı başına toplam mesafe ne kadar? | dogru | – | `SELECT "carrier", SUM("distance_km") AS "sum_distance_km" FROM "dataset_ornek_lojistik_verisi" GROUP BY "carrier" ORDER BY "sum_distance_km" DESC` |
| zor-01 | Öğrenciler | Bilgisayar Mühendisliği okuyan ve notu 3'ten yüksek olan öğrenciler kimler? | dogru | – | `SELECT * FROM "dataset_ornek_ogrenciler_verisi" WHERE "department" = 'Bilgisayar Muhendisligi' AND "gpa" > 3` |
| zor-02 | Öğrenciler | Notu genel ortalamanın üzerinde olan öğrencileri listele | dogru | – | `SELECT * FROM "dataset_ornek_ogrenciler_verisi" WHERE "gpa" > (SELECT AVG("gpa") FROM "dataset_ornek_ogrenciler_verisi")` |
| zor-03 | Öğrenciler | Birden fazla öğrencisi olan bölümler hangileri? | dogru | – | `SELECT "department", COUNT(*) AS "kayit_sayisi" FROM "dataset_ornek_ogrenciler_verisi" GROUP BY "department" HAVING COUNT(*) > 1 ORDER BY "department"` |
| zor-04 | Öğrenciler | Ankara dışında yaşayan kaç öğrenci var? | dogru | – | `SELECT COUNT(*) AS "kayit_sayisi" FROM "dataset_ornek_ogrenciler_verisi" WHERE "city" <> 'Ankara'` |
| zor-05 | Araçlar | 2023 ve sonrası üretilen hibrit araçların ortalama fiyatı nedir? | dogru | – | `SELECT AVG("price") AS "avg_price" FROM "dataset_ornek_araclar_verisi" WHERE "fuel" = 'Hybrid' AND "year" >= 2023` |
| zor-06 | Araçlar | Benzinli olmayan araçları pahalıdan ucuza sırala | dogru | – | `SELECT * FROM "dataset_ornek_araclar_verisi" WHERE "fuel" <> 'Gasoline' ORDER BY "price" DESC` |
| zor-07 | Araçlar | Her yakıt türündeki en pahalı aracın fiyatı nedir? | dogru | – | `SELECT "fuel", "price" FROM "dataset_ornek_araclar_verisi" WHERE ("fuel", "price") IN (SELECT "fuel", MAX("price") FROM "dataset_ornek_araclar_verisi" GROUP BY "fuel") ORDER BY "fuel"` |
| zor-08 | Satışlar | Toplamda en az gelir getiren bölge hangisi? | dogru | – | `SELECT "region", SUM("revenue") AS "sum_revenue" FROM "dataset_ornek_satislar_verisi" GROUP BY "region" HAVING SUM("revenue") = (SELECT MIN(v) FROM (SELECT SUM("revenue") AS v FROM "dataset_ornek_satislar_verisi" GROUP BY "region"))` |
| zor-09 | Satışlar | 10 Ocak 2025'ten sonraki satışların toplam geliri nedir? | dogru | – | `SELECT SUM("revenue") AS "sum_revenue" FROM "dataset_ornek_satislar_verisi" WHERE "order_date" > '2025-01-10'` |
| zor-10 | Satışlar | Bölge ve kategoriye göre toplam satış gelirini göster | dogru | – | `SELECT "region", "category", SUM("revenue") AS "sum_revenue" FROM "dataset_ornek_satislar_verisi" GROUP BY "region", "category" ORDER BY "sum_revenue" DESC` |
| zor-11 | Satışlar | Toplam geliri 35000'i geçen bölgeler hangileri? | dogru | – | `SELECT "region", SUM("revenue") AS "sum_revenue" FROM "dataset_ornek_satislar_verisi" GROUP BY "region" HAVING SUM("revenue") > 35000 ORDER BY "region"` |
| zor-12 | Sinema | Bilet başına geliri hesaplayıp filmlerle birlikte göster | dogru | – | `SELECT "film", ("revenue" * 1.0 / NULLIF("tickets_sold", 0)) AS "revenue_per_tickets_sold" FROM "dataset_ornek_sinema_verisi"` |
| zor-13 | Spor | Her ligde en çok puanı olan takım hangisi? | dogru | – | `SELECT * FROM "dataset_ornek_spor_verisi" WHERE ("league", "points") IN (SELECT "league", MAX("points") FROM "dataset_ornek_spor_verisi" GROUP BY "league") ORDER BY "league"` |
| zor-14 | Finans | Her ayın kârını hesapla | dogru | – | `SELECT "month", ("revenue" - "expenses") AS "kar" FROM "dataset_ornek_finans_verisi"` |
| zor-15 | Etkinlikler | Katılımcı başına bütçesi en yüksek etkinlik hangisi? | dogru | – | `SELECT *, ("budget" * 1.0 / NULLIF("attendees", 0)) AS "budget_per_attendees" FROM "dataset_ornek_etkinlikler_verisi" WHERE ("budget" * 1.0 / NULLIF("attendees", 0)) = (SELECT MAX(("budget" * 1.0 / NULLIF("attendees", 0))) FROM "dataset_ornek_etkinlikler_verisi")` |
| zor-16 | Lojistik | Teslim edilmemiş gönderilerin ortalama mesafesi kaç km? | dogru | – | `SELECT AVG("distance_km") AS "avg_distance_km" FROM "dataset_ornek_lojistik_verisi" WHERE "status" <> 'Delivered'` |
| yanitlanamaz-01 | Öğrenciler | Öğrencilerin yaş ortalaması kaç? | red | – | – |
| yanitlanamaz-02 | Araçlar | Hangi aracın motor hacmi en büyük? | red | – | – |
| yanitlanamaz-03 | Satışlar | En sadık müşterimiz kim? | red | – | – |
| yanitlanamaz-04 | Sinema | Filmlerin yönetmenleri kimler? | red | – | – |
| yanitlanamaz-05 | Lojistik | Kargoların ortalama ağırlığı nedir? | red | – | – |
| yanitlanamaz-06 | İklim | Yarın Nairobi'de hava nasıl olacak? | red | – | – |
