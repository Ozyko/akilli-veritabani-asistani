# VeriAsistanı

**VeriAsistanı**, farklı konulara ait CSV/TSV dosyalarını ayrı çalışma alanlarında düzenleyip doğal dilde sorgulayan, yerel çalışan bir veri analizi prototipidir. İlk çalıştırmada 10 örnek konu alanı hazır gelir: öğrenciler, araçlar, satışlar, iklim, sinema, spor, finans, kütüphane, etkinlikler ve lojistik. Yeni klasörlerle başka konular da eklenebilir.

![Ana ekran](docs/ekran/1-ana-ekran.png)

| Sorgu sonucu ve açıklaması | Grafik |
|---|---|
| ![Sorgu sonucu](docs/ekran/2-sorgu-sonucu.png) | ![Grafik](docs/ekran/3-grafik.png) |
| **Anlaşılmayan soruyu reddetme** | **Veritabanı tasarımı** |
| ![Reddetme](docs/ekran/4-reddetme.png) | ![Veritabanı tasarımı](docs/ekran/5-veritabani-tasarimi.png) |
| **Veride olmayan değer uyarısı** | **Veri sözlüğü** |
| ![Değer uyarısı](docs/ekran/7-deger-uyarisi.png) | ![Veri sözlüğü](docs/ekran/8-veri-sozlugu.png) |

Görüntüler depodaki örnek verilerle, anahtarsız demo modunda alınmıştır.

Proje raporu: [PDF](rapor/Akilli_Veritabani_Asistani_Rapor.pdf) · [Word](rapor/Akilli_Veritabani_Asistani_Rapor.docx)

## Öne çıkanlar

- Koyu/açık tema ve Türkçe/İngilizce arayüz
- Sol menüden konu çalışma alanı seçimi ve yeni alan oluşturma
- Bir kerede en fazla 10 CSV/TSV dosyası içe aktarma (dosya başına 25 MB, 100.000 satır)
- Başlıklardan şema keşfi ve dosya açıklamasını kullanan sözlüksel RAG bağlamı (embedding/vector veritabanı yok)
- Türkçe/İngilizce soru → SQL, salt okunur sorgu doğrulama ve seçili alana sınırlama
- Sonuç tablosunda arama/sıralama, basit grafik, SQL kopyalama, CSV indirme
- Soruları tarayıcıda kaydedip yeniden çalıştırma
- Son 100 tamamlanan sorgunun sonuç kopyasını SQLite geçmişinde saklama; sonucu görüntüleme ve güncel veri üzerinde yeniden çalıştırma
- Gemini anahtarı eklemek isteğe bağlı; anahtarsız mod sınırlı demo sorgu kalıpları kullanır
- LLM modunda tek adımlı öz-düzeltme: SQL hata verirse veya hiç satır döndürmezse hata modele gönderilir ve bir kez düzeltme istenir
- Veri sözlüğü: sütunlara birim, ölçek veya anlam yazma (ör. `gpa`: “0–4 ölçeğinde”); LLM bağlamına eklenir
- Değer uyarısı: filtredeki değer veride hiç yoksa sonucun yanlış olabileceğini söyler ve gerçek değerleri gösterir (yerel, modelsiz)
- Üretilen SQL'i düzenleyip aynı güvenlik sınırlarıyla yeniden çalıştırma
- Doğrulanmış örnekler: “Doğru” olarak işaretlenen soru–SQL çiftleri, LLM modunda benzer sorulara örnek olur
- Veritabanı tasarımı: sistemin anlatımından tablo, ilişki ve `CREATE TABLE` taslağı; bellek içi deneme ve kullanıcı onayı
- Her başarılı sorguda görünen yedi adımlı işlem izi (düzeltme istendiyse sekiz)
- Anahtarsız demo modunda sayım, toplam/ortalama, bir veya iki sütuna göre gruplama, metin/sayı/tarih filtreleri, olumsuz koşullar ("Ankara dışında", "hibrit olmayan"), ortalamayla karşılaştırma, grup koşulları ("toplam geliri 35000'i geçen bölgeler"), "her ligde en yüksek", "bilet başına gelir" gibi oranlar, kâr (gelir − gider) ve en yüksek/en düşük N kayıt
- İki anlama gelebilen soruyu tahmin etmek yerine nedenini söyleyerek reddetme (ör. "Hangi bölgede gelir en yüksek?": tek sipariş mi, toplam mı?)
- Türkçe Excel CSV'leri: noktalı virgül, "12,5" gibi ondalıklar, Windows-1254 harfler; baştaki sıfırlar korunur
- Demo modunda her sonucun üstünde sorgunun ne yaptığını ve hangi filtreleri uyguladığını anlatan sade açıklama

## Çalıştırma

1. Python 3.10+ kur.
2. Bu klasörde terminal açıp `python app.py` (Windows: `py app.py`) çalıştır.
3. Tarayıcıda `http://127.0.0.1:8000` adresini aç.

VS Code ile başlatmak için önce VS Code penceresine tıkla, sonra menüden **Terminal → Run Task → Run VeriAsistani (Python API)** seç. İstersen VS Code aktifken `Ctrl+Shift+P` yazıp **Tasks: Run Task** seçeneğini açabilirsin. Bu kısayol tarayıcı penceresinde farklı çalışır. Görev sunucuyu başlatır ve uygulamayı tarayıcıda açar. Sunucu terminalini kapatmak için `Ctrl+C` kullan. Live Server'ın `:5500` adresi yalnızca statik önizlemedir; API bağlantısı için `:8000` adresini kullan.

Yalnızca Python standart kütüphanesi gerekir. İlk açılışta örnek `assistant.sqlite3` veritabanı hazırlanır. Yerel veritabanı `.gitignore` ile Git dışında tutulur; örnek CSV dosyaları depoya eklenebilir.

## Gemini API anahtarı ne işe yarar?

Anahtar, uygulamanın Gemini'ye istek göndermesine izin verir. Gemini, kullanıcının sorusu ile seçili çalışma alanının tablo/alan şemasını kullanarak SQL taslağı üretir. Anahtarsız demo modu yalnızca önceden tanımlanmış sınırlı soru kalıplarını tanır; Gemini bağlantısı daha çeşitli soruların çevrilmesine yardımcı olur.

Uygulamada sağ üstteki **Gemini** düğmesini aç, Google AI Studio'dan aldığın anahtarı gir ve bağlantı testini başlat. Anahtar uygulama çalışırken bellekte tutulur, veritabanına yazılmaz. Sunucuyu yeniden başlatınca güvenlik için anahtarı tekrar girmen gerekir. Google'a soru metni, seçili alanın şeması ve açıklamaları, varsa doğruladığın soru–SQL örnekleri gönderilir. Tekrarlayan kategori değerleri (ör. yakıt türleri) yalnızca Gemini penceresindeki kutuyu işaretlersen eklenir; CSV satırları gönderilmez. Sağlayıcıya veri göndermek istemiyorsan anahtarı ekleme. Anahtarı GitHub'a, README'ye veya kaynak koda koyma. Gemini'nin güncel OpenAI uyumlu arabirimi kullanılmaktadır.

Her bağlantı testi ve Gemini sorgusu API isteği gönderir. Üretilen SQL hata verir veya boş dönerse en fazla bir düzeltme isteği daha gönderilir. Kota/model sınırı dolduğunda 429 alınabilir; bu durumda uygulama otomatik yeniden deneme yapmaz. Faturalandırmayı etkinleştirmek ücret oluşturabilir; ücretsiz kullanımda kalmak istiyorsan açma. Kota durumunu AI Studio'daki [rate limits](https://aistudio.google.com/rate-limit) sayfasından incele. Geçmiş sonucu görüntülemek yeni API isteği yapmaz; **Yinele** yeni bir sorgu gönderir.

Model menüsünden kullanılabilir Gemini modelini seçebilir veya listede olmayan bir model kimliğini girebilirsin; erişim Google hesabına ve seçilen modelin API desteğine bağlıdır. Sorgu ekranındaki **Genel veri analisti**, **İş analisti** ve **Veri kalite denetçisi** profilleri, Gemini'ye verilen yönlendirmeyi değiştirir. Bunlar ayrı modeller değildir; anahtarsız demo kalıpları da bu profillerle genişlemez.

## Veritabanı tasarımı

Sol menüdeki **Veritabanı tasarla** penceresine kurmak istediğin sistemi yaz (ör. “Klinikte hasta ve randevu takibi”). Uygulama:

1. Anahtarsız modda altı hazır şablondan (öğrenci, klinik, kütüphane, e-ticaret, otel, personel) eşleşeni seçer; eşleşme yoksa reddeder. LLM bağlıysa taslağı model hazırlar.
2. Tablo ve sütun adlarını, türleri ve ilişkileri denetler. `CREATE TABLE` metnini her zaman `schema_design.py` yazar; modelin döndürdüğü metin SQL olarak çalıştırılmaz.
3. Taslağı bellek içi SQLite'ta kurar, örnek kayıt ekler, ilişkileri JOIN ile ve yabancı anahtar kısıtını hatalı bir kayıtla dener.
4. Yalnızca sen onaylarsan yeni bir çalışma alanında **boş** tablolar oluşturur.

Normalizasyon denetimi basittir: tekrarlayan sütun grupları (`telefon1`, `telefon2`) ve ilişkisiz tablolar için uyarır, 3NF'yi kanıtlamaz. LLM ile tasarım yalnızca sahte model yanıtlarıyla test edildi; tasarım kalitesi ölçülmedi.

## Güvenlik ve prototip sınırları

Yerel API yalnızca uygulamanın kendi sayfasından gelen istekleri kabul eder; başka bir sitenin tarayıcı üzerinden gönderdiği istek 403 ile reddedilir.

Sorgu akışı yalnızca seçili çalışma alanının tablolarını bağlama alır; SQL tek bir `SELECT` (veya `WITH ... SELECT`) olarak doğrulanır ve salt okunur SQLite bağlantısında çalışır. En fazla 100 satır gösterilir; bu sınır SQL metni değiştirilmeden, satırlar okunurken uygulanır ve sonuç kesildiyse ekranda belirtilir. 10 saniyeyi aşan sorgular açıklayıcı bir mesajla durdurulur. Bu önlemler sınıf demosu için tasarlanmıştır. Uygulama tek kullanıcılıdır; oturum açma, ekip paylaşımı, kurumsal yetkilendirme, yedekleme ve üretim dağıtımı içermez. Gerçek öğrenci, müşteri veya hassas şirket verisi yükleme.

GitHub'a göndermeden önce `assistant.sqlite3` içindeki yerel verileri ve `.env` dosyalarını depoya eklemediğini kontrol et. `.gitignore` bunları dışlar; daha önce Git ile izlemeye alındılarsa dosyayı depodan ayrıca çıkarmak gerekir. API anahtarı hiçbir zaman kaynak dosyalara yazılmamalıdır.

## Araştırma eşleştirmesi ve kontroller

Yedi adım, yedi ayrı yapay zekâ modeli değildir; tek bir istekte sırayla çalışan doğrulama, şema getirme, yönlendirme, SQL üretme, denetleme, yürütme ve sonuç kontrol fonksiyonlarıdır. Makalelerde geçen çoklu SQL adayı seçme, vector RAG ve kamu benchmark skorları bu prototipte uygulanmış/ölçülmüş değildir. Anahtarsız demo modu belli kalıpları destekler ve sorudaki her sözcüğün SQL'de bir karşılığını arar (`demo_query.py`). Karşılığı bulunmayan bir sözcük kalırsa isteği reddeder ve o sözcüğü gösterir. Olumsuz koşullar ("olmayan", "dışındaki"), tarih ifadeleri ("ocak ayında"), birden fazla sütuna göre gruplama ve tablolar arası birleştirme desteklenmez. Bu yöntem kural tabanlıdır; her olası soruda doğruluk garantisi vermez, bu yüzden açıklamayı ve SQL'i kontrol et. Kaynakların her biri ve uygulamadaki gerçek karşılığı [araştırma eşleştirme notunda](RESEARCH_ALIGNMENT.md) açıklanır.

Çevrimdışı regresyon kontrolleri için `python -m unittest discover -s tests -v` çalıştır. 51 test; on başlangıç alanını, arayüzdeki 80 örnek soruyu, beklenen sonucu yazılı 70'ten fazla Türkçe/İngilizce demo sorusunu, reddedilmesi gereken 18 soruyu, 100.000 satırlık veride gruplamayı ve alt sorguları, Türkçe/İngilizce sorguları, aynı klasörde birden fazla kaynağı, yinelenen klasör adlarını, gruplamayı, içe aktarma/silmeyi, salt okunur SQL sınırını, alanlar arası veri yalıtımını, öz-düzeltme adımını, veritabanı tasarımını ve HTTP uçlarını kontrol eder. Arayüzdeki bütün panel ve düğmeler için `node tests/arayuz/dene.mjs` (Node 22+ ve Chrome/Edge) 54 adımı geçici bir veritabanıyla dener. Bunlar küçük işlev regresyonlarıdır; Spider/BIRD/EHRSQL/TURSpider doğruluk skoru değildir. Uygulama veritabanının yerini `DATABASE_PATH` ortam değişkeniyle ayarlayabilirsin; boş bir yol ilk açılışta örnek çalışma alanlarını oluşturur.

## Türkçe Text-to-SQL ölçümü

`eval/sorular.json`, on örnek alandan 54 Türkçe soru içerir: doğru SQL'i yazılmış 48 soru (16 kolay, 16 orta, 16 zor) ve verilerle yanıtlanamayan 6 soru. `eval/olc.py` üretilen SQL'i çalıştırır ve sonucunu doğru SQL'in sonucuyla karşılaştırır (yürütme doğruluğu, EX). Sütun sırası ve fazladan sütunlar hata sayılmaz; satırlar ve sayılar aynı olmalıdır.

```powershell
python eval/olc.py --mod demo
python eval/olc.py --mod llm
```

İkinci komut Gemini anahtarını gizli olarak sorar ve 54 API isteği (düzeltme gerekirse soru başına bir tane daha) gönderir; ilk SQL ile düzeltilmiş SQL aynı çalıştırmada ayrı ayrı puanlanır. Kota veya bağlantı hatasında ölçüm durur ve sonuç "eksik" olarak kaydedilir. Sonuçlar `eval/sonuclar/` klasörüne yazılır.

| Mod | EX | Yanlış cevap | Yanıtlanamaz soruyu reddetme |
|---|---|---|---|
| Demo, ilk kurallar | 23 / 48 (%47,9) | 0 / 54 | 6 / 6 |
| Demo, son kurallar | 48 / 48 (%100,0)* | 0 / 54 | 6 / 6 |
| Gemma 3 12B int8, yalnızca şema | 31 / 48 (%64,6) | 18 / 54 | 4 / 6 |
| Gemma 3 12B int8 + öz-düzeltme | 32 / 48 (%66,7) | 17 / 54 | 4 / 6 |
| Gemma + veri sözlüğü | 36 / 48 (%75,0) | 13 / 54 | 4 / 6 |
| Gemma + veri sözlüğü + öz-düzeltme | 37 / 48 (%77,1) | 12 / 54 | 4 / 6 |
| Gemma + veri sözlüğü + kategori değerleri (öz-düzeltme sonucu değiştirmedi) | 39 / 48 (%81,2) | 11 / 54 | 4 / 6 |
| Gemini 3.5 Flash-Lite + veri sözlüğü (ücretsiz kota) | 46 / 48 (%95,8) | 2 / 54 | 6 / 6 |
| Gemini 4 Hydrogen (varsayılan) | tamamlanmadı: kota doldu; ilk 7 kolay sorunun 6'sı doğru | – | – |

\* Kurallar bu setteki reddedilen sorular incelenerek genişletildi; tam puan bağımsız bir başarı ölçüsü değildir. Demo modunun genellemesi, kuralları görmeyen Gemma 3 12B'ye yazdırılan sorularla ölçüldü (doğru SQL'ler demo çalıştırılmadan önce yazılıp depoya eklendi):

| Bağımsız set | İlk çalıştırma | Yanlış | Kurallar düzeltildikten sonra |
|---|---|---|---|
| 1 (50 soru) | 19 / 50 (%38,0) | 2 | 47 / 50, yanlış 0 |
| 2 (32 soru) | 21 / 32 (%65,6) | 1 | 29 / 32, yanlış 0 |

Gerçek genelleme düzeyini "İlk çalıştırma" sütunu gösterir. Diğer setler `--sorular sorular_yeni`, `sorular_bagimsiz` veya `sorular_bagimsiz2` ile ölçülür. Test seti küçüktür, küçük örnek tablolara dayanır ve bu proje için yapay zekâ yardımıyla hazırlanmıştır; Spider, BIRD veya TURSpider skorlarıyla karşılaştırılamaz.

## Kısa demo akışı

1. Öğrenciler alanında “Kaç öğrenci var?” sorusunu çalıştır; tablo ve üretilen SQL'i göster.
2. Grafik görünümüne geç, soruyu kaydet ve tekrar çalıştır.
3. İklim alanında “Bölgelere göre ortalama sıcaklık” örneğini dene; şema bağlamı ile işlem adımlarını aç.
4. Araçlar alanında model sıralamasını, tablo aramasını ve CSV indirmeyi göster.
5. Sinema, spor, finans, kütüphane, etkinlikler ve lojistik klasörlerine dönüp her birinden bir örnek sorgu çalıştır.
6. Yeni konu klasörü oluşturup bir veya daha fazla CSV içe aktar; farklı kaynakların aynı alanda durabildiğini göster.
7. **Veritabanı tasarla** penceresinde bir taslak oluştur, denemeleri göster ve onayla.
8. Koyu/açık tema ve dil düğmelerini, Gemini ayar penceresindeki anahtar açıklamasını göster.

Sunum cümlesi: “Bu prototip, farklı veri konularını ayrı çalışma alanlarında tutuyor; şema tabanlı bağlamla doğal dil sorusunu salt okunur SQL'e çevirip denetlenebilir tablo veya grafik sonucu sunuyor.”
