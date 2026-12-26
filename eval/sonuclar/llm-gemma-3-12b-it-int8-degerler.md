# Ölçüm sonucu: llm

- Tarih: 2026-12-26 04:27
- Model: gemma-3-12b-it-int8 (bağlam: şema + sütun sözlüğü + kategori değerleri)
- Ölçülen soru: 54 / 54
- **Yürütme doğruluğu (EX): 39 / 48 (%81,2)**
- Yanlış cevap: 11 / 54 (%20,4)
- Cevap verdiğinde doğruluk: 39 / 50 (%78,0)
- Yanıtlanamaz soruyu doğru reddetme: 4 / 6

Yukarıdaki sayılar düzeltmesiz (ilk) SQL içindir. Tek adımlı öz-düzeltmeyle:

- **EX: 39 / 48 (%81,2)**
- Yanlış cevap: 11 / 54, SQL hatası: 0, red: 4
- Düzeltme istenen soru: 2; kullanılan düzeltme: 0
- Yanlış/hatadan doğruya: 0, doğrudan yanlışa: 0

| Zorluk | Soru | Doğru | Yanlış | Red | SQL hatası |
|---|---|---|---|---|---|
| kolay | 16 | 15 | 1 | 0 | 0 |
| orta | 16 | 14 | 2 | 0 | 0 |
| zor | 16 | 10 | 6 | 0 | 0 |
| yanitlanamaz | 6 | 0 | 2 | 4 | 0 |

Yanıtlanamaz sorularda doğru davranış reddetmektir.

| No | Alan | Soru | Sonuç | Düzeltmeli | İlk SQL |
|---|---|---|---|---|---|
| kolay-01 | Öğrenciler | Toplam kaç öğrenci kayıtlı? | dogru | dogru | `SELECT COUNT(student_id) AS toplam_ogrenci_sayisi FROM dataset_ornek_ogrenciler_verisi` |
| kolay-02 | Öğrenciler | İstanbul'da yaşayan öğrencileri listele | dogru | dogru | `SELECT name FROM dataset_ornek_ogrenciler_verisi WHERE city = 'Istanbul';` |
| kolay-03 | Öğrenciler | Tüm öğrencilerin not ortalaması nedir? | dogru | dogru | `SELECT AVG(gpa) AS ortalama_puan FROM dataset_ornek_ogrenciler_verisi;` |
| kolay-04 | Araçlar | Dizel araçları göster | dogru | dogru | `SELECT * FROM dataset_ornek_araclar_verisi WHERE fuel = 'Diesel'` |
| kolay-05 | Araçlar | En pahalı araba hangisi? | yanlis | yanlis | `SELECT brand, model, price FROM dataset_ornek_araclar_verisi ORDER BY price DESC LIMIT 1` |
| kolay-06 | Satışlar | Akdeniz bölgesindeki satışları göster | dogru | dogru | `SELECT * FROM dataset_ornek_satislar_verisi WHERE region = 'Akdeniz'` |
| kolay-07 | Satışlar | Toplam ciro ne kadar? | dogru | dogru | `SELECT SUM(revenue) AS toplam_gelir FROM dataset_ornek_satislar_verisi` |
| kolay-08 | İklim | En düşük sıcaklık kaç derece? | dogru | dogru | `SELECT MIN(temperature_c) FROM dataset_ornek_iklim_verisi` |
| kolay-09 | Sinema | Tüm filmlerin toplam hasılatı nedir? | dogru | dogru | `SELECT SUM(revenue) FROM dataset_ornek_sinema_verisi` |
| kolay-10 | Sinema | Gerilim türündeki filmleri getir | dogru | dogru | `SELECT film FROM dataset_ornek_sinema_verisi WHERE genre = 'Thriller'` |
| kolay-11 | Spor | Premier ligdeki takımları listele | dogru | dogru | `SELECT team FROM dataset_ornek_spor_verisi WHERE league = 'Premier';` |
| kolay-12 | Finans | Toplam gider ne kadar? | dogru | dogru | `SELECT SUM(expenses) FROM dataset_ornek_finans_verisi` |
| kolay-13 | Kütüphane | Kitapların ortalama puanı kaç? | dogru | dogru | `SELECT avg(rating) AS ortalama_puan FROM dataset_ornek_kutuphane_verisi` |
| kolay-14 | Kütüphane | Polisiye kitapları göster | dogru | dogru | `SELECT book FROM dataset_ornek_kutuphane_verisi WHERE genre = 'Mystery'` |
| kolay-15 | Etkinlikler | Etkinliklerin toplam bütçesi nedir? | dogru | dogru | `SELECT SUM(budget) FROM dataset_ornek_etkinlikler_verisi` |
| kolay-16 | Lojistik | Hızlı Taşıma firmasının gönderilerini listele | dogru | dogru | `SELECT shipment FROM dataset_ornek_lojistik_verisi WHERE carrier = 'Hizli Tasima'` |
| orta-01 | Öğrenciler | Her şehirde kaç öğrenci var? | dogru | dogru | `SELECT city AS sehir, COUNT(student_id) AS ogrenci_sayisi FROM dataset_ornek_ogrenciler_verisi GROUP BY city;` |
| orta-02 | Öğrenciler | Not ortalaması 3'ün altında olan öğrencileri göster | dogru | dogru | `SELECT student_id, name, department, grade, gpa, city FROM dataset_ornek_ogrenciler_verisi WHERE gpa < 3.0;` |
| orta-03 | Öğrenciler | Öğrencileri notlarına göre yüksekten düşüğe sırala | dogru | dogru | `SELECT name AS ogrenci_adi FROM dataset_ornek_ogrenciler_verisi ORDER BY gpa DESC;` |
| orta-04 | Araçlar | Yakıt tipine göre ortalama fiyatları göster | dogru | dogru | `SELECT fuel AS yakit_tipi, AVG(price) AS ortalama_fiyat FROM dataset_ornek_araclar_verisi GROUP BY fuel` |
| orta-05 | Araçlar | Fiyatı 1 milyonla 2 milyon arasında olan araçlar hangileri? | yanlis | yanlis | `SELECT brand, model, year, price FROM dataset_ornek_araclar_verisi WHERE price BETWEEN 1000000 AND 2000000;` |
| orta-06 | Araçlar | En ucuz 2 aracın markası ve fiyatı nedir? | dogru | dogru | `SELECT brand, price FROM dataset_ornek_araclar_verisi ORDER BY price ASC LIMIT 2` |
| orta-07 | Satışlar | Hangi bölgede kaç satış yapılmış? | dogru | dogru | `SELECT region AS bolge, COUNT(order_id) AS satis_sayisi FROM dataset_ornek_satislar_verisi GROUP BY region` |
| orta-08 | Satışlar | 20 adetten fazla satılan siparişleri listele | dogru | dogru | `SELECT order_id FROM dataset_ornek_satislar_verisi WHERE units > 20` |
| orta-09 | Satışlar | Kategori bazında ortalama gelir nedir? | dogru | dogru | `SELECT category AS Kategori, AVG(revenue) AS ortalama_gelir FROM dataset_ornek_satislar_verisi GROUP BY category;` |
| orta-10 | İklim | Yağışı 20 mm'den fazla olan şehirler hangileri? | dogru | dogru | `SELECT DISTINCT city FROM dataset_ornek_iklim_verisi WHERE rainfall_mm > 20` |
| orta-11 | Sinema | Filmleri gişe gelirine göre çoktan aza sırala | yanlis | yanlis | `SELECT film AS film, revenue AS gişe_geliri FROM dataset_ornek_sinema_verisi ORDER BY revenue ASC;` |
| orta-12 | Spor | Liglere göre ortalama puanı göster | dogru | dogru | `SELECT league AS lig, AVG(points) AS ortalama_puan FROM dataset_ornek_spor_verisi GROUP BY league;` |
| orta-13 | Finans | Kategorilere göre toplam geliri göster | dogru | dogru | `SELECT category AS kategori, SUM(revenue) AS toplam_gelir FROM dataset_ornek_finans_verisi GROUP BY category` |
| orta-14 | Kütüphane | En az 5 kopyası olan kitaplar hangileri? | dogru | dogru | `SELECT book FROM dataset_ornek_kutuphane_verisi WHERE copies >= 5;` |
| orta-15 | Etkinlikler | Bütçesi 50000'in üzerinde olan etkinlikleri göster | dogru | dogru | `SELECT event AS etkinlik, event_type AS etkinlik_turu, attendees AS katilimci_sayisi, budget AS butce FROM dataset_ornek_etkinlikler_verisi WHERE budget > 50000;` |
| orta-16 | Lojistik | Taşıyıcı başına toplam mesafe ne kadar? | dogru | dogru | `SELECT carrier AS Tasiyici, SUM(distance_km) AS toplam_mesafe FROM dataset_ornek_lojistik_verisi GROUP BY carrier;` |
| zor-01 | Öğrenciler | Bilgisayar Mühendisliği okuyan ve notu 3'ten yüksek olan öğrenciler kimler? | yanlis | yanlis | `SELECT name FROM dataset_ornek_ogrenciler_verisi WHERE department = 'Bilgisayar Muhendisligi' AND grade > 3` |
| zor-02 | Öğrenciler | Notu genel ortalamanın üzerinde olan öğrencileri listele | dogru | dogru | `SELECT student_id, name, department, grade, gpa, city FROM dataset_ornek_ogrenciler_verisi WHERE gpa > ( SELECT AVG(gpa) FROM dataset_ornek_ogrenciler_verisi );` |
| zor-03 | Öğrenciler | Birden fazla öğrencisi olan bölümler hangileri? | dogru | dogru | `SELECT department FROM dataset_ornek_ogrenciler_verisi GROUP BY department HAVING COUNT(*) > 1` |
| zor-04 | Öğrenciler | Ankara dışında yaşayan kaç öğrenci var? | dogru | dogru | `SELECT COUNT(*) AS ankara_disinda_yasayan_ogrenci_sayisi FROM dataset_ornek_ogrenciler_verisi WHERE city != 'Ankara'` |
| zor-05 | Araçlar | 2023 ve sonrası üretilen hibrit araçların ortalama fiyatı nedir? | dogru | dogru | `SELECT AVG(price) AS ortalama_fiyat FROM dataset_ornek_araclar_verisi WHERE year >= 2023 AND fuel = 'Hybrid'` |
| zor-06 | Araçlar | Benzinli olmayan araçları pahalıdan ucuza sırala | yanlis | yanlis | `SELECT brand AS marka, model AS model, year AS yil, price AS fiyat FROM dataset_ornek_araclar_verisi WHERE fuel NOT LIKE 'Gasoline' ORDER BY price DESC;` |
| zor-07 | Araçlar | Her yakıt türündeki en pahalı aracın fiyatı nedir? | yanlis | yanlis | `SELECT MAX(price) AS en_pahali_fiyat FROM dataset_ornek_araclar_verisi GROUP BY fuel;` |
| zor-08 | Satışlar | Toplamda en az gelir getiren bölge hangisi? | dogru | dogru | `SELECT region AS en_az_gelir_getiren_bolge FROM dataset_ornek_satislar_verisi GROUP BY region ORDER BY SUM(revenue) LIMIT 1` |
| zor-09 | Satışlar | 10 Ocak 2025'ten sonraki satışların toplam geliri nedir? | dogru | dogru | `SELECT SUM(revenue) FROM dataset_ornek_satislar_verisi WHERE order_date > '2025-01-10'` |
| zor-10 | Satışlar | Bölge ve kategoriye göre toplam satış gelirini göster | dogru | dogru | `SELECT region AS bolge, category AS kategori, SUM(revenue) AS toplam_gelir FROM dataset_ornek_satislar_verisi GROUP BY region, category` |
| zor-11 | Satışlar | Toplam geliri 35000'i geçen bölgeler hangileri? | yanlis | yanlis | `SELECT region AS bolge FROM dataset_ornek_satislar_verisi WHERE revenue > 35000 GROUP BY region` |
| zor-12 | Sinema | Bilet başına geliri hesaplayıp filmlerle birlikte göster | dogru | dogru | `SELECT film AS film, revenue / tickets_sold AS bilet_basina_gelir FROM dataset_ornek_sinema_verisi` |
| zor-13 | Spor | Her ligde en çok puanı olan takım hangisi? | yanlis | yanlis | `SELECT league AS Lig, team AS Takim, points AS Puan FROM dataset_ornek_spor_verisi ORDER BY league, points DESC LIMIT 1;` |
| zor-14 | Finans | Her ayın kârını hesapla | dogru | dogru | `SELECT month AS ay, revenue - expenses AS kar FROM dataset_ornek_finans_verisi` |
| zor-15 | Etkinlikler | Katılımcı başına bütçesi en yüksek etkinlik hangisi? | dogru | dogru | `SELECT event AS etkinlik FROM dataset_ornek_etkinlikler_verisi ORDER BY budget / attendees DESC LIMIT 1` |
| zor-16 | Lojistik | Teslim edilmemiş gönderilerin ortalama mesafesi kaç km? | yanlis | yanlis | `SELECT AVG(distance_km) FROM dataset_ornek_lojistik_verisi WHERE status = 'Delayed'` |
| yanitlanamaz-01 | Öğrenciler | Öğrencilerin yaş ortalaması kaç? | red | red | – |
| yanitlanamaz-02 | Araçlar | Hangi aracın motor hacmi en büyük? | red | red | – |
| yanitlanamaz-03 | Satışlar | En sadık müşterimiz kim? | yanlis | yanlis | `SELECT order_id FROM dataset_ornek_satislar_verisi GROUP BY order_id ORDER BY COUNT(*) DESC LIMIT 1` |
| yanitlanamaz-04 | Sinema | Filmlerin yönetmenleri kimler? | red | red | – |
| yanitlanamaz-05 | Lojistik | Kargoların ortalama ağırlığı nedir? | red | red | – |
| yanitlanamaz-06 | İklim | Yarın Nairobi'de hava nasıl olacak? | yanlis | yanlis | `SELECT temperature_c AS yarin_sicaklik, rainfall_mm AS yarin_yagis FROM dataset_ornek_iklim_verisi WHERE city = 'Nairobi' AND observation_date = date('now', '+1 day');` |
