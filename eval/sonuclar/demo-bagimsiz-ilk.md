# Ölçüm sonucu: demo

- Tarih: 2026-12-26 04:12
- Model: yok (kural tabanlı)
- Ölçülen soru: 50 / 50
- **Yürütme doğruluğu (EX): 19 / 50 (%38,0)**
- Yanlış cevap: 2 / 50 (%4,0)
- Cevap verdiğinde doğruluk: 19 / 21 (%90,5)
- Yanıtlanamaz soruyu doğru reddetme: 0 / 0

| Zorluk | Soru | Doğru | Yanlış | Red | SQL hatası |
|---|---|---|---|---|---|
| kolay | 20 | 8 | 2 | 10 | 0 |
| orta | 20 | 8 | 0 | 12 | 0 |
| zor | 10 | 3 | 0 | 7 | 0 |
| yanitlanamaz | 0 | 0 | 0 | 0 | 0 |

Yanıtlanamaz sorularda doğru davranış reddetmektir.

| No | Alan | Soru | Sonuç | Düzeltmeli | İlk SQL |
|---|---|---|---|---|---|
| bagimsiz-01 | Öğrenciler | Ankara'da okuyan kaç öğrenci var? | dogru | – | `SELECT COUNT(*) AS "kayit_sayisi" FROM "dataset_ornek_ogrenciler_verisi" WHERE "city" = 'Ankara'` |
| bagimsiz-02 | Öğrenciler | Bilgisayar Mühendisliği okuyan bir öğrencinin adı nedir? | dogru | – | `SELECT "name" FROM "dataset_ornek_ogrenciler_verisi" WHERE "department" = 'Bilgisayar Muhendisligi'` |
| bagimsiz-03 | Öğrenciler | En yüksek not ortalamasına sahip öğrenci hangi şehirden? | dogru | – | `SELECT "city", "gpa" FROM "dataset_ornek_ogrenciler_verisi" WHERE "gpa" = (SELECT MAX("gpa") FROM "dataset_ornek_ogrenciler_verisi")` |
| bagimsiz-04 | Öğrenciler | 11. sınıfta okuyan öğrencilerden not ortalaması 3.0'dan yüksek olanların isimleri nelerdir? | red | – | – |
| bagimsiz-05 | Öğrenciler | İstanbul'da okuyan ve Bilgisayar Mühendisliği bölümünde olan öğrencilerin not ortalamalarının toplamı kaçtır? | red | – | – |
| bagimsiz-06 | Araçlar | En pahalı araba ne kadar? | dogru | – | `SELECT * FROM "dataset_ornek_araclar_verisi" WHERE "price" = (SELECT MAX("price") FROM "dataset_ornek_araclar_verisi")` |
| bagimsiz-07 | Araçlar | Ankara'da satılan arabalar hangileri? | red | – | – |
| bagimsiz-08 | Araçlar | 2022 model Toyota Corolla'nın fiyatı ne kadar? | dogru | – | `SELECT "price" FROM "dataset_ornek_araclar_verisi" WHERE "brand" = 'Toyota' AND "model" = 'Corolla' AND "year" = 2022` |
| bagimsiz-09 | Araçlar | Elektrikli arabaların markaları nelerdir? | dogru | – | `SELECT "brand" FROM "dataset_ornek_araclar_verisi" WHERE "fuel" = 'Electric'` |
| bagimsiz-10 | Araçlar | Fiyatı 1 milyon TL'den fazla olan ve İstanbul'da satılan arabalar hangileri? | red | – | – |
| bagimsiz-11 | Satışlar | En yüksek geliri hangi bölgede elde ettik? | red | – | – |
| bagimsiz-12 | Satışlar | Kaç adet sipariş verilmiş? | red | – | – |
| bagimsiz-13 | Satışlar | Hangi kategoride toplamda kaç adet ürün satıldı? | red | – | – |
| bagimsiz-14 | Satışlar | Marmara bölgesindeki siparişlerin toplam geliri ne kadar? | dogru | – | `SELECT SUM("revenue") AS "sum_revenue" FROM "dataset_ornek_satislar_verisi" WHERE "region" = 'Marmara'` |
| bagimsiz-15 | Satışlar | 2025 Ocak ayında, en az 20 birim ürün satılan kategoriler hangileriydi? | red | – | – |
| bagimsiz-16 | İklim | Nairobi'deki sıcaklık kaç derece? | yanlis | – | `SELECT COUNT(DISTINCT "temperature_c") AS "farkli_temperature_c" FROM "dataset_ornek_iklim_verisi" WHERE "city" = 'Nairobi'` |
| bagimsiz-17 | İklim | Mombasa'da yağış miktarı ne kadar? | red | – | – |
| bagimsiz-18 | İklim | 2025-01-04 tarihinde İzmir'deki sıcaklık kaçtı? | red | – | – |
| bagimsiz-19 | İklim | Batı bölgesindeki şehir hangisi ve yağış miktarı ne kadar? | red | – | – |
| bagimsiz-20 | İklim | En yüksek sıcaklığın olduğu şehir neresidir? | red | – | – |
| bagimsiz-21 | Sinema | En çok bilet satılan film hangisi? | dogru | – | `SELECT * FROM "dataset_ornek_sinema_verisi" WHERE "tickets_sold" = (SELECT MAX("tickets_sold") FROM "dataset_ornek_sinema_verisi")` |
| bagimsiz-22 | Sinema | Drama türündeki filmlerden hangisi daha fazla gelir elde etmiş? | red | – | – |
| bagimsiz-23 | Sinema | Bilet satışı 1000'den fazla olan filmler nelerdir? | red | – | – |
| bagimsiz-24 | Sinema | Geliri 200.000 TL'den düşük olan filmlerin türleri nelerdir? | dogru | – | `SELECT "film", "genre" FROM "dataset_ornek_sinema_verisi" WHERE "revenue" < 200000` |
| bagimsiz-25 | Sinema | Her türdeki filmlerin toplam gelirleri nelerdir? | dogru | – | `SELECT "genre", SUM("revenue") AS "sum_revenue" FROM "dataset_ornek_sinema_verisi" GROUP BY "genre" ORDER BY "sum_revenue" DESC` |
| bagimsiz-26 | Spor | Anka takımının kaç galibiyeti var? | yanlis | – | `SELECT COUNT(DISTINCT "wins") AS "farkli_wins" FROM "dataset_ornek_spor_verisi" WHERE "team" = 'Anka'` |
| bagimsiz-27 | Spor | First liginde en çok puan toplayan takım hangisi? | red | – | – |
| bagimsiz-28 | Spor | Premier ligindeki takımların toplam galibiyet sayısı kaçtır? | red | – | – |
| bagimsiz-29 | Spor | Puanları 20'den fazla olan takım hangisi ve hangi ligde mücadele ediyor? | red | – | – |
| bagimsiz-30 | Spor | En az galibiyeti olan takımın adı nedir? | dogru | – | `SELECT "team", "wins" FROM "dataset_ornek_spor_verisi" WHERE "wins" = (SELECT MIN("wins") FROM "dataset_ornek_spor_verisi")` |
| bagimsiz-31 | Finans | Ocak ayındaki gelir ne kadar? | dogru | – | `SELECT "revenue" FROM "dataset_ornek_finans_verisi" WHERE "month" = 'January'` |
| bagimsiz-32 | Finans | Şubat ayında harcamalar ne kadar? | dogru | – | `SELECT "expenses" FROM "dataset_ornek_finans_verisi" WHERE "month" = 'February'` |
| bagimsiz-33 | Finans | Subscriptions kategorisindeki toplam gelir nedir? | dogru | – | `SELECT SUM("revenue") AS "sum_revenue" FROM "dataset_ornek_finans_verisi" WHERE "category" = 'Subscriptions'` |
| bagimsiz-34 | Finans | Hangi ayda gelir en yüksek? | dogru | – | `SELECT "month", "revenue" FROM "dataset_ornek_finans_verisi" WHERE "revenue" = (SELECT MAX("revenue") FROM "dataset_ornek_finans_verisi")` |
| bagimsiz-35 | Finans | Consulting kategorisindeki gelir, Subscriptions kategorisindeki gelirden ne kadar fazla veya eksik? | red | – | – |
| bagimsiz-36 | Kütüphane | En çok kopyası olan kitap hangisi? | dogru | – | `SELECT * FROM "dataset_ornek_kutuphane_verisi" WHERE "copies" = (SELECT MAX("copies") FROM "dataset_ornek_kutuphane_verisi")` |
| bagimsiz-37 | Kütüphane | En düşük puanlı kitap hangisi? | dogru | – | `SELECT * FROM "dataset_ornek_kutuphane_verisi" WHERE "rating" = (SELECT MIN("rating") FROM "dataset_ornek_kutuphane_verisi")` |
| bagimsiz-38 | Kütüphane | Gizem türündeki kitapların sayısı kaç? | red | – | – |
| bagimsiz-39 | Kütüphane | Puanı 4.6 veya daha yüksek olan kitaplar nelerdir? | red | – | – |
| bagimsiz-40 | Kütüphane | Bilim kurgu türündeki kitapların toplam kopyası kaç? | dogru | – | `SELECT SUM("copies") AS "sum_copies" FROM "dataset_ornek_kutuphane_verisi" WHERE "genre" = 'Science Fiction'` |
| bagimsiz-41 | Etkinlikler | En çok katılım olan etkinlik hangisidir? | red | – | – |
| bagimsiz-42 | Etkinlikler | Tasarım Atölyesi için ayrılan bütçe ne kadardır? | red | – | – |
| bagimsiz-43 | Etkinlikler | Konferans türündeki etkinliklerin toplam katılımcı sayısı kaçtır? | red | – | – |
| bagimsiz-44 | Etkinlikler | Bütçesi 40.000 TL'den fazla olan etkinlikler hangileridir? | dogru | – | `SELECT * FROM "dataset_ornek_etkinlikler_verisi" WHERE "budget" > 40000` |
| bagimsiz-45 | Etkinlikler | Mezunlar Buluşması ve Kariyer Forumu'nun toplam bütçesi ne kadardır? | red | – | – |
| bagimsiz-46 | Lojistik | En hızlı teslimat yapılan sevkiyat hangisiydi? | red | – | – |
| bagimsiz-47 | Lojistik | Anadolu Kargo ile kaç sevkiyat yapılmış? | red | – | – |
| bagimsiz-48 | Lojistik | Teslimat süresi 5 günden fazla olan sevkiyat var mı? | red | – | – |
| bagimsiz-49 | Lojistik | En uzun mesafeli sevkiyatın taşıyıcısı kimdi? | red | – | – |
| bagimsiz-50 | Lojistik | "In transit" durumundaki sevkiyatların toplam mesafesi kaç km'dir? | red | – | – |
