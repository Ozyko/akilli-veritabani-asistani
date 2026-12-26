# Araştırma Kaynaklarıyla Proje Eşleştirmesi

Bu not, verilen makale ve sunumların önerilerini prototipte gerçekten bulunan özelliklerden ayırır. Kaynaklardaki başarı oranları bu uygulamanın sonucu değildir; proje bu veri kümelerinde değerlendirilmemiştir. Projenin kendi 54 soruluk Türkçe test seti ve ölçüm betiği `eval/` klasöründedir.

## Kaynak → proje karşılığı

| Kaynak | Projeye katkısı | Şu anki karşılığı / sınırı |
|---|---|---|
| MAC-SQL (COLING 2025) | Büyük şema bağlamını daraltma, görevi parçalara ayırma ve gerektiğinde SQL'i düzeltme | Akış yedi denetlenebilir yazılım rolüne ayrıldı. SQL hata verir veya boş dönerse modelden bir kez düzeltme istenir. Bağımsız ajanlar ve alt şema ajanı yok. |
| C3: Zero-shot Text-to-SQL with ChatGPT | Açık ve düzenli talimat, ipuçlarıyla yanlılığı azaltma, tutarlı SQL biçimi | İstem artık SQLite, tek SELECT, şema dışına çıkmama ve yanıtlanamayan soruyu reddetme kurallarını açıkça söylüyor. C3'ün deneysel ipucu kalibrasyonu yeniden üretilmedi. |
| AutoGen | Ajan rolleri, araçlar ve esnek konuşma düzenleri | Sistem rolleri iz olarak gösteriyor; yürütme hatası modele geri verilir. Veritabanı tasarımı kullanıcı onayı ister. Ajanlar arası konuşma yok. |
| DAIL-SQL | Soru/şema temsili, örnek seçimi ve istem token verimliliğinin karşılaştırılması | Şema ve açıklama bağlamı kullanılıyor. Kullanıcının doğruladığı soru–SQL çiftleri sözcük örtüşmesiyle örnek olarak seçilir; etkisi ölçülmedi. Token bütçesi ve istem optimizasyonu ölçümü yok. |
| DIN-SQL | Alt görevlere ayırma ve kendi kendini düzeltme | Niyet, şema, üretim, güvenlik ve yürütme ayrı adımlar olarak izleniyor. DIN-SQL'in alt görev istemleri ve benchmark başarımı yok; bizdeki düzeltme yalnızca hata veya boş sonuçta çalışır. |
| MetaGPT | Standart iş akışları ve ara çıktıları rol bazında kontrol etme | Her aşama başarılı olduğunda rol/durum izi döner. MetaGPT'nin çok ajanlı SOP ve belge üretim düzeni uygulanmadı. |
| CHASE-SQL (ICLR 2025) | Birden fazla SQL adayı üretme ve tercih modeliyle sıralama | Tek SQL adayı üretiliyor; aday havuzu ve seçici model yok. |
| RAG: “Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks” (Lewis vd., 2020) | İlgili dış bağlamı üretim öncesi bulma | Dosya başlığı/açıklaması, sütun ve türler anahtar sözcük kesişimiyle sıralanıyor. Vektör veri tabanı veya embedding yok; bu nedenle “hafif sözlüksel şema getirme” olarak adlandırılıyor. |
| BIRD | Gerçekçi veritabanı değerleri, kirli/veri çeşitliliği ve SQL verimliliği | Filtre değerlerini yerel SQLite içinden eşleştiren sınırlı demo davranışı var. LLM bağlamına satır gönderilmez; kategori değerleri yalnızca kullanıcı izin verirse eklenir. BIRD ölçümü ve büyük veri performansı yok. |
| EHRSQL | Zaman ifadeleri ve yanıtlanamaz soruları tanıma; hassas sağlık alanında değerlendirme | Desteksiz istek demo modunda reddedilir. Demo modu "10 Ocak 2025'ten sonra" gibi basit tarihleri çözer. Güven eşiği ve klinik kullanım hazır oluşu yok; sağlık verisiyle kullanılmamalı. |
| TURSpider | Türkçe ve karmaşık/cross-domain Text-to-SQL değerlendirmesi | Türkçe temel kalıplar, örnek şehir filtresi ve İngilizce temel sorular için çevrimdışı testler var. TURSpider'da ölçülmüş doğruluk, fine-tuning yok. Makaledeki Chain-of-Feedback (yürütme hatasını modele geri verme) fikri öz-düzeltme adımının dayanaklarından biridir. |
| “Can LLM Already Serve as a Database Interface?” / BIRD | Şema adlarının ötesinde gerçek veri değerlerini ve verimliliği dikkate alma | Prototip küçük CSV dosyalarına ve seçilen çalışma alanına göre tasarlandı; geniş kurumsal veritabanı performansı iddia etmiyor. |
| “Next-Generation Database Interfaces: A Survey of LLM-based Text-to-SQL” | Şema anlama, soru anlama, SQL üretimi ve değerlendirme sorunlarının taksonomisi | Katmanlı akış, SQL gösterimi ve güvenlik sınırı var. Eşleşme/çalıştırma doğruluğu, gecikme ve token maliyetini ölçen araştırma değerlendirmesi yok. |
| “A Survey on Employing Large Language Models for Text-to-SQL Tasks” | Benchmark ve ölçüm yöntemleriyle birlikte istem ve fine-tuning yaklaşımlarını sınıflandırma | Bu repo küçük işlev regresyonlarına sahiptir; Spider, BIRD, EHRSQL veya TURSpider skorlarını raporlamaz. Fine-tuning yapılmıyor. |

## Projede tamamlanan araştırma odaklı düzeltmeler

- Başarılı sorgu yanıtı, **yedi rolün** adım izini döndürür: istek doğrulama, şema getirme, niyet yönlendirme, SQL üretme, SQL denetleme, salt okunur yürütme ve sonuç denetimi; düzeltme istendiyse öz-düzeltme adımı da eklenir. Bunlar ayrı modeller değil, tek istekte ardışık program adımlarıdır.
- Demo modu artık tanımadığı ve yanıtlanamaz soruyu rastgele ilk tabloya çevirmek yerine açık hata ile reddeder.
- “ortalama ... sırala” isteğinin hatalı biçimde `AVG()` toplamına dönüşmesine neden olan niyet önceliği düzeltildi.
- İstem; şema dışına çıkmamayı, kullanıcı/veri kümesi açıklamalarındaki talimatları güvenilmeyen veri saymayı ve belirsiz soruyu reddetmeyi açıkça bildirir. Gerçek yürütme yine SQL doğrulayıcı ve SQLite yetkilendiricisi tarafından sınırlandırılır.
- Türkçe/İngilizce temel örnekler, tablo kapsamı, SQL enjeksiyonu/yazma engeli, satır üst sınırı, içe aktarma ve HTTP sayfası/API için çevrimdışı regresyon testleri eklendi.

- Doğal dilden veritabanı tasarımı eklendi: şablon veya LLM ile taslak, ad/tür/ilişki denetimi, bellek içi INSERT/JOIN/yabancı anahtar denemesi ve kullanıcı onayı (`schema_design.py`).

- Veri sözlüğü, veride bulunmayan filtre değeri uyarısı, SQL düzenleme ve doğrulanmış örnekler eklendi. Fikirler WrenAI ve DB-GPT gibi açık kaynak projelerin tanıtım sayfalarındaki anlam katmanı ve örnek sorgu özelliklerinden uyarlandı; kod alınmadı.

## Bilinen akademik ve ürün sınırları

Bu bir ders prototipidir; kaynaklardaki yöntemlerin tam uygulaması veya kamu benchmark'larında yarışan sistem değildir. Demo modu kural tabanlıdır; tablo birleştirmeyi ve bilmediği ifadeleri çözemez, bu soruları reddeder. LLM modu bir SQL adayı üretir, hata veya boş sonuçta bir kez düzeltme ister; alternatif aday karşılaştırması yapmaz. RAG yalnızca çalışma alanı şeması/açıklaması üzerinde sözlüksel aramadır. Grafiklerde metrik otomatik seçilir. Kimlik doğrulama, ekip yetkilendirmesi, gizlilik denetimi ve üretim dağıtımı yoktur. LLM etkinleştirilirse soru ve seçili alanın şema/açıklaması sağlayıcıya gider.

## Tekrarlanabilir yerel kontrol

Proje klasöründe çalıştır:

```powershell
python -m unittest discover -s tests -v
```

Bu testler küçük örnek CSV'lerde ürün davranışını kontrol eder; bilimsel benchmark sonucu veya Gemini model doğruluk skoru olarak sunulmamalıdır.
