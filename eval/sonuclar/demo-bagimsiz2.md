# Ölçüm sonucu: demo

- Tarih: 2026-12-26 04:23
- Model: yok (kural tabanlı)
- Ölçülen soru: 32 / 32
- **Yürütme doğruluğu (EX): 29 / 32 (%90,6)**
- Yanlış cevap: 0 / 32 (%0,0)
- Cevap verdiğinde doğruluk: 29 / 29 (%100,0)
- Yanıtlanamaz soruyu doğru reddetme: 0 / 0

| Zorluk | Soru | Doğru | Yanlış | Red | SQL hatası |
|---|---|---|---|---|---|
| kolay | 8 | 7 | 0 | 1 | 0 |
| orta | 15 | 15 | 0 | 0 | 0 |
| zor | 9 | 7 | 0 | 2 | 0 |
| yanitlanamaz | 0 | 0 | 0 | 0 | 0 |

Yanıtlanamaz sorularda doğru davranış reddetmektir.

| No | Alan | Soru | Sonuç | Düzeltmeli | İlk SQL |
|---|---|---|---|---|---|
| bagimsiz2-01 | Öğrenciler | En yüksek not ortalaması olan öğrenci kimdir? | dogru | – | `SELECT * FROM "dataset_ornek_ogrenciler_verisi" WHERE "gpa" = (SELECT MAX("gpa") FROM "dataset_ornek_ogrenciler_verisi")` |
| bagimsiz2-02 | Öğrenciler | Bilgisayar Mühendisliği bölümünde okuyan öğrencilerin not ortalamalarının toplamı nedir? | dogru | – | `SELECT SUM("gpa") AS "sum_gpa" FROM "dataset_ornek_ogrenciler_verisi" WHERE "department" = 'Bilgisayar Muhendisligi'` |
| bagimsiz2-03 | Öğrenciler | 11. sınıfta okuyan kaç öğrenci var? | dogru | – | `SELECT COUNT(*) AS "kayit_sayisi" FROM "dataset_ornek_ogrenciler_verisi" WHERE "grade" = 11` |
| bagimsiz2-04 | Öğrenciler | Not ortalaması 3.0'dan yüksek olan ve İstanbul'da okuyan öğrencilerin isimleri nelerdir? | dogru | – | `SELECT "name" FROM "dataset_ornek_ogrenciler_verisi" WHERE "city" = 'Istanbul' AND "gpa" > 3.0` |
| bagimsiz2-05 | Araçlar | En ucuz araba ne kadar? | dogru | – | `SELECT * FROM "dataset_ornek_araclar_verisi" WHERE "price" = (SELECT MIN("price") FROM "dataset_ornek_araclar_verisi")` |
| bagimsiz2-06 | Araçlar | 2022 model Toyota var mı? | dogru | – | `SELECT * FROM "dataset_ornek_araclar_verisi" WHERE "brand" = 'Toyota' AND "year" = 2022` |
| bagimsiz2-07 | Araçlar | Dizel yakıt tipi olan araba hangi şehirde bulunuyor? | dogru | – | `SELECT "city" FROM "dataset_ornek_araclar_verisi" WHERE "fuel" = 'Diesel'` |
| bagimsiz2-08 | Araçlar | En pahalı arabanın markası nedir? | dogru | – | `SELECT "brand", "price" FROM "dataset_ornek_araclar_verisi" WHERE "price" = (SELECT MAX("price") FROM "dataset_ornek_araclar_verisi")` |
| bagimsiz2-09 | Araçlar | Elektrikli arabaların ortalama fiyatı ne kadar? | dogru | – | `SELECT AVG("price") AS "avg_price" FROM "dataset_ornek_araclar_verisi" WHERE "fuel" = 'Electric'` |
| bagimsiz2-10 | Satışlar | Kaç tane sipariş 2025-01-05 tarihinde verilmiş? | dogru | – | `SELECT COUNT(*) AS "kayit_sayisi" FROM "dataset_ornek_satislar_verisi" WHERE "order_date" = '2025-01-05'` |
| bagimsiz2-11 | Satışlar | Elektronik kategorisindeki siparişlerin toplam geliri ne kadar? | dogru | – | `SELECT SUM("revenue") AS "sum_revenue" FROM "dataset_ornek_satislar_verisi" WHERE "category" = 'Elektronik'` |
| bagimsiz2-12 | Satışlar | Hangi kategorideki sipariş sayısı en fazla? | dogru | – | `SELECT "category", COUNT(*) AS "kayit_sayisi" FROM "dataset_ornek_satislar_verisi" GROUP BY "category" HAVING COUNT(*) = (SELECT MAX(v) FROM (SELECT COUNT(*) AS v FROM "dataset_ornek_satislar_verisi" GROUP BY "category"))` |
| bagimsiz2-13 | Satışlar | Marmara bölgesindeki siparişlerin ortalama birim sayısı kaçtır? | dogru | – | `SELECT AVG("units") AS "avg_units" FROM "dataset_ornek_satislar_verisi" WHERE "region" = 'Marmara'` |
| bagimsiz2-14 | İklim | Batı bölgesindeki şehir hangisi? | dogru | – | `SELECT "city" FROM "dataset_ornek_iklim_verisi" WHERE "region" = 'West'` |
| bagimsiz2-15 | İklim | 2025-01-04 tarihinde Ege bölgesindeki sıcaklık kaçtı? | dogru | – | `SELECT "temperature_c" FROM "dataset_ornek_iklim_verisi" WHERE "region" = 'Aegean' AND "observation_date" = '2025-01-04'` |
| bagimsiz2-16 | İklim | Yağış miktarı 22 mm olan şehir neresidir? | dogru | – | `SELECT "city" FROM "dataset_ornek_iklim_verisi" WHERE "rainfall_mm" = 22` |
| bagimsiz2-17 | Sinema | Drama türündeki filmlerin toplam hasılatı ne kadar? | dogru | – | `SELECT SUM("revenue") AS "sum_revenue" FROM "dataset_ornek_sinema_verisi" WHERE "genre" = 'Drama'` |
| bagimsiz2-18 | Sinema | Hangi film en az bilet satmıştır? | dogru | – | `SELECT * FROM "dataset_ornek_sinema_verisi" WHERE "tickets_sold" = (SELECT MIN("tickets_sold") FROM "dataset_ornek_sinema_verisi")` |
| bagimsiz2-19 | Sinema | Thriller türündeki filmin hasılatı kaç liradır? | dogru | – | `SELECT "film", "revenue" FROM "dataset_ornek_sinema_verisi" WHERE "genre" = 'Thriller'` |
| bagimsiz2-20 | Spor | Premier liginde kaç takım var? | dogru | – | `SELECT COUNT(*) AS "kayit_sayisi" FROM "dataset_ornek_spor_verisi" WHERE "league" = 'Premier'` |
| bagimsiz2-21 | Spor | En çok puanı hangi takım topladı? | dogru | – | `SELECT * FROM "dataset_ornek_spor_verisi" WHERE "points" = (SELECT MAX("points") FROM "dataset_ornek_spor_verisi")` |
| bagimsiz2-22 | Spor | First liginde kaç galibiyet var? | dogru | – | `SELECT SUM("wins") AS "sum_wins" FROM "dataset_ornek_spor_verisi" WHERE "league" = 'First'` |
| bagimsiz2-23 | Spor | Puanı 18 veya daha fazla olan takım hangisi? | dogru | – | `SELECT * FROM "dataset_ornek_spor_verisi" WHERE "points" >= 18` |
| bagimsiz2-24 | Spor | Hangi takımın galibiyet sayısı, puan sayısından daha fazladır? | red | – | – |
| bagimsiz2-25 | Kütüphane | Roman türündeki kitapların ortalama puanı kaç? | red | – | – |
| bagimsiz2-26 | Kütüphane | Puanı 4.6'dan yüksek olan kitaplar nelerdir? | dogru | – | `SELECT * FROM "dataset_ornek_kutuphane_verisi" WHERE "rating" > 4.6` |
| bagimsiz2-27 | Kütüphane | Tarih türündeki kitaplardan kaç tane var? | dogru | – | `SELECT COUNT(*) AS "kayit_sayisi" FROM "dataset_ornek_kutuphane_verisi" WHERE "genre" = 'History'` |
| bagimsiz2-28 | Kütüphane | En düşük puanlı kitap hangisidir ve puanı kaçtır? | dogru | – | `SELECT "book", "rating" FROM "dataset_ornek_kutuphane_verisi" WHERE "rating" = (SELECT MIN("rating") FROM "dataset_ornek_kutuphane_verisi")` |
| bagimsiz2-29 | Etkinlikler | Mezunlar Buluşması ile Kariyer Forumu arasındaki katılımcı farkı nedir? | red | – | – |
| bagimsiz2-30 | Lojistik | Teslimat süresi 4 günden fazla olan sevkiyatların toplam mesafesi kaç km'dir? | dogru | – | `SELECT SUM("distance_km") AS "sum_distance_km" FROM "dataset_ornek_lojistik_verisi" WHERE "delivery_days" > 4` |
| bagimsiz2-31 | Lojistik | "In transit" durumundaki sevkiyatların taşıyıcıları nelerdir? | dogru | – | `SELECT "shipment", "carrier" FROM "dataset_ornek_lojistik_verisi" WHERE "status" = 'In transit'` |
| bagimsiz2-32 | Lojistik | En uzun mesafeli sevkiyatın teslimat süresi kaç gündür? | dogru | – | `SELECT "shipment", "delivery_days", "distance_km" FROM "dataset_ornek_lojistik_verisi" WHERE "distance_km" = (SELECT MAX("distance_km") FROM "dataset_ornek_lojistik_verisi")` |
