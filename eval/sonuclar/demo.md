# Ölçüm sonucu: demo

- Tarih: 2026-12-26 02:31
- Model: yok (kural tabanlı)
- Ölçülen soru: 54 / 54
- **Yürütme doğruluğu (EX): 23 / 48 (%47,9)**
- Yanlış cevap: 0 / 54 (%0,0)
- Cevap verdiğinde doğruluk: 23 / 23 (%100,0)
- Yanıtlanamaz soruyu doğru reddetme: 6 / 6

| Zorluk | Soru | Doğru | Yanlış | Red | SQL hatası |
|---|---|---|---|---|---|
| kolay | 16 | 13 | 0 | 3 | 0 |
| orta | 16 | 10 | 0 | 6 | 0 |
| zor | 16 | 0 | 0 | 16 | 0 |
| yanitlanamaz | 6 | 0 | 0 | 6 | 0 |

Yanıtlanamaz sorularda doğru davranış reddetmektir.

| No | Alan | Soru | Sonuç | Düzeltmeli | İlk SQL |
|---|---|---|---|---|---|
| kolay-01 | Öğrenciler | Toplam kaç öğrenci kayıtlı? | dogru | – | `SELECT COUNT(*) AS "kayit_sayisi" FROM "dataset_ornek_ogrenciler_verisi"` |
| kolay-02 | Öğrenciler | İstanbul'da yaşayan öğrencileri listele | red | – | – |
| kolay-03 | Öğrenciler | Tüm öğrencilerin not ortalaması nedir? | dogru | – | `SELECT AVG("gpa") AS "avg_gpa" FROM "dataset_ornek_ogrenciler_verisi"` |
| kolay-04 | Araçlar | Dizel araçları göster | dogru | – | `SELECT * FROM "dataset_ornek_araclar_verisi" WHERE "fuel" = 'Diesel'` |
| kolay-05 | Araçlar | En pahalı araba hangisi? | dogru | – | `SELECT * FROM "dataset_ornek_araclar_verisi" WHERE "price" = (SELECT MAX("price") FROM "dataset_ornek_araclar_verisi")` |
| kolay-06 | Satışlar | Akdeniz bölgesindeki satışları göster | dogru | – | `SELECT * FROM "dataset_ornek_satislar_verisi" WHERE "region" = 'Akdeniz'` |
| kolay-07 | Satışlar | Toplam ciro ne kadar? | dogru | – | `SELECT SUM("revenue") AS "sum_revenue" FROM "dataset_ornek_satislar_verisi"` |
| kolay-08 | İklim | En düşük sıcaklık kaç derece? | red | – | – |
| kolay-09 | Sinema | Tüm filmlerin toplam hasılatı nedir? | dogru | – | `SELECT SUM("revenue") AS "sum_revenue" FROM "dataset_ornek_sinema_verisi"` |
| kolay-10 | Sinema | Gerilim türündeki filmleri getir | dogru | – | `SELECT * FROM "dataset_ornek_sinema_verisi" WHERE "genre" = 'Thriller'` |
| kolay-11 | Spor | Premier ligdeki takımları listele | dogru | – | `SELECT * FROM "dataset_ornek_spor_verisi" WHERE "league" = 'Premier'` |
| kolay-12 | Finans | Toplam gider ne kadar? | dogru | – | `SELECT SUM("expenses") AS "sum_expenses" FROM "dataset_ornek_finans_verisi"` |
| kolay-13 | Kütüphane | Kitapların ortalama puanı kaç? | dogru | – | `SELECT AVG("rating") AS "avg_rating" FROM "dataset_ornek_kutuphane_verisi"` |
| kolay-14 | Kütüphane | Polisiye kitapları göster | dogru | – | `SELECT * FROM "dataset_ornek_kutuphane_verisi" WHERE "genre" = 'Mystery'` |
| kolay-15 | Etkinlikler | Etkinliklerin toplam bütçesi nedir? | dogru | – | `SELECT SUM("budget") AS "sum_budget" FROM "dataset_ornek_etkinlikler_verisi"` |
| kolay-16 | Lojistik | Hızlı Taşıma firmasının gönderilerini listele | red | – | – |
| orta-01 | Öğrenciler | Her şehirde kaç öğrenci var? | dogru | – | `SELECT "city", COUNT(*) AS "kayit_sayisi" FROM "dataset_ornek_ogrenciler_verisi" GROUP BY "city" ORDER BY "kayit_sayisi" DESC` |
| orta-02 | Öğrenciler | Not ortalaması 3'ün altında olan öğrencileri göster | dogru | – | `SELECT * FROM "dataset_ornek_ogrenciler_verisi" WHERE "gpa" < 3` |
| orta-03 | Öğrenciler | Öğrencileri notlarına göre yüksekten düşüğe sırala | dogru | – | `SELECT * FROM "dataset_ornek_ogrenciler_verisi" ORDER BY "gpa" DESC` |
| orta-04 | Araçlar | Yakıt tipine göre ortalama fiyatları göster | dogru | – | `SELECT "fuel", AVG("price") AS "avg_price" FROM "dataset_ornek_araclar_verisi" GROUP BY "fuel" ORDER BY "avg_price" DESC` |
| orta-05 | Araçlar | Fiyatı 1 milyonla 2 milyon arasında olan araçlar hangileri? | red | – | – |
| orta-06 | Araçlar | En ucuz 2 aracın markası ve fiyatı nedir? | red | – | – |
| orta-07 | Satışlar | Hangi bölgede kaç satış yapılmış? | red | – | – |
| orta-08 | Satışlar | 20 adetten fazla satılan siparişleri listele | red | – | – |
| orta-09 | Satışlar | Kategori bazında ortalama gelir nedir? | dogru | – | `SELECT "category", AVG("revenue") AS "avg_revenue" FROM "dataset_ornek_satislar_verisi" GROUP BY "category" ORDER BY "avg_revenue" DESC` |
| orta-10 | İklim | Yağışı 20 mm'den fazla olan şehirler hangileri? | red | – | – |
| orta-11 | Sinema | Filmleri gişe gelirine göre çoktan aza sırala | dogru | – | `SELECT * FROM "dataset_ornek_sinema_verisi" ORDER BY "revenue" DESC` |
| orta-12 | Spor | Liglere göre ortalama puanı göster | dogru | – | `SELECT "league", AVG("points") AS "avg_points" FROM "dataset_ornek_spor_verisi" GROUP BY "league" ORDER BY "avg_points" DESC` |
| orta-13 | Finans | Kategorilere göre toplam geliri göster | dogru | – | `SELECT "category", SUM("revenue") AS "sum_revenue" FROM "dataset_ornek_finans_verisi" GROUP BY "category" ORDER BY "sum_revenue" DESC` |
| orta-14 | Kütüphane | En az 5 kopyası olan kitaplar hangileri? | red | – | – |
| orta-15 | Etkinlikler | Bütçesi 50000'in üzerinde olan etkinlikleri göster | dogru | – | `SELECT * FROM "dataset_ornek_etkinlikler_verisi" WHERE "budget" > 50000` |
| orta-16 | Lojistik | Taşıyıcı başına toplam mesafe ne kadar? | dogru | – | `SELECT "carrier", SUM("distance_km") AS "sum_distance_km" FROM "dataset_ornek_lojistik_verisi" GROUP BY "carrier" ORDER BY "sum_distance_km" DESC` |
| zor-01 | Öğrenciler | Bilgisayar Mühendisliği okuyan ve notu 3'ten yüksek olan öğrenciler kimler? | red | – | – |
| zor-02 | Öğrenciler | Notu genel ortalamanın üzerinde olan öğrencileri listele | red | – | – |
| zor-03 | Öğrenciler | Birden fazla öğrencisi olan bölümler hangileri? | red | – | – |
| zor-04 | Öğrenciler | Ankara dışında yaşayan kaç öğrenci var? | red | – | – |
| zor-05 | Araçlar | 2023 ve sonrası üretilen hibrit araçların ortalama fiyatı nedir? | red | – | – |
| zor-06 | Araçlar | Benzinli olmayan araçları pahalıdan ucuza sırala | red | – | – |
| zor-07 | Araçlar | Her yakıt türündeki en pahalı aracın fiyatı nedir? | red | – | – |
| zor-08 | Satışlar | Toplamda en az gelir getiren bölge hangisi? | red | – | – |
| zor-09 | Satışlar | 10 Ocak 2025'ten sonraki satışların toplam geliri nedir? | red | – | – |
| zor-10 | Satışlar | Bölge ve kategoriye göre toplam satış gelirini göster | red | – | – |
| zor-11 | Satışlar | Toplam geliri 35000'i geçen bölgeler hangileri? | red | – | – |
| zor-12 | Sinema | Bilet başına geliri hesaplayıp filmlerle birlikte göster | red | – | – |
| zor-13 | Spor | Her ligde en çok puanı olan takım hangisi? | red | – | – |
| zor-14 | Finans | Her ayın kârını hesapla | red | – | – |
| zor-15 | Etkinlikler | Katılımcı başına bütçesi en yüksek etkinlik hangisi? | red | – | – |
| zor-16 | Lojistik | Teslim edilmemiş gönderilerin ortalama mesafesi kaç km? | red | – | – |
| yanitlanamaz-01 | Öğrenciler | Öğrencilerin yaş ortalaması kaç? | red | – | – |
| yanitlanamaz-02 | Araçlar | Hangi aracın motor hacmi en büyük? | red | – | – |
| yanitlanamaz-03 | Satışlar | En sadık müşterimiz kim? | red | – | – |
| yanitlanamaz-04 | Sinema | Filmlerin yönetmenleri kimler? | red | – | – |
| yanitlanamaz-05 | Lojistik | Kargoların ortalama ağırlığı nedir? | red | – | – |
| yanitlanamaz-06 | İklim | Yarın Nairobi'de hava nasıl olacak? | red | – | – |
