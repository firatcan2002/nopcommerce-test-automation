# Proje ilerlemesi

## Mimari ve teknolojiler

- nopCommerce 5.00.2, http://localhost:8090/ üzerinde çalışıyor.
- PostgreSQL 18.4, 127.0.0.1:55432 üzerinde izole bir küme kullanıyor. Veritabanı nop_qa, 47 yayımlanmış ürün ve 16 kategori içeriyor.
- Uygulama, veritabanı ve DPAPI ile korunan yerel bilgiler %LOCALAPPDATA%\NopSmoke altında. Otomasyon deposu ayrı.
- Python 3.14, Selenium 4.52.0, pytest 9.2.0, Allure 2.46.2 (CLI), allure-pytest 2.16.2 ve pytest-html 4.2.0 kullanılıyor.
- Page Object Model (POM) kullanılıyor. `pages/base_page.py` ortak WebDriverWait, görünürlük, tıklama, metin okuma ve Highlighter işlemlerini yönetiyor.
- `HomePage`, `ProductPage`, `LoginPage` ve `CartPage` kendi sayfa seçicilerini ve etkileşimlerini içeriyor. Sayfa geçişlerinde aynı Chrome oturumu ve Highlighter kullanılıyor.
- `CatalogPage` ortak ürün listesi ve boş sonuç işlemlerini içeriyor. `SearchPage` arama doğrulamasını, `CategoryPage` kategori geçişlerini, filtreleri ve sıralamayı yönetiyor. AJAX güncellemeleri için eski sonuç elemanının DOM'dan kaldırılması ve yeni sonuçların hazır olması bekleniyor.
- `RegistrationPage`, `LoginPage` ve `AccountPage` kayıt, giriş doğrulamaları ve hesap bilgilerini yönetiyor. `HomePage` oturum durumunu, çıkış ve hesap bağlantılarını kapsıyor.
- `tests/conftest.py` bağımsız Chrome oturumlarını, çalıştırma seçeneklerini, `home` fixture'ını ve hata eklerini yönetiyor. Test tarayıcısında loopback dışı web trafiği engelleniyor ve Selenium Manager çevrimdışı çalışıyor.
- `ShoppingListPage` sepet ve favori satırlarını, miktarları ve silmeyi ortak yönetiyor. `CartPage` otomatik miktar güncellemesini ve toplamları, `WishlistPage` seçimli aktarımı ve favori güncellemelerini yönetiyor. Parasal değerler `Decimal` olarak okunuyor.
- `CheckoutPage` tek sayfalı checkout adımlarını, adresleri, kargoyu ve ödeme özetini yönetiyor. `CompletedOrderPage`, `OrderHistoryPage` ve `OrderDetailsPage` sipariş sonrası doğrulamaları içeriyor.
- `ChangePasswordPage` parola değiştirme ve doğrulama akışını, `OrderDetailsPage` sipariş iptalini ve ayrıntıya erişim kontrolünü kapsıyor.
- `tests/test_smoke.py`, `tests/test_search.py`, `tests/test_catalog.py`, `tests/test_auth.py`, `tests/test_shopping.py`, `tests/test_checkout.py` ve `tests/test_extended.py` toplam 108 senaryoyu içeriyor.

## Tamamlanan aşamalar

- Aşama 1 — Bağımsız Git deposu ve başlangıç otomasyon altyapısı.
- Aşama 1.5 — İzole veritabanı, örnek veriler, gerçek smoke testleri, Slow/Headless ve raporlama doğrulandı.
- RTM ve kurulum bulguları traceability.md ve installation.md dosyalarında kayıtlı.
- Aşama 1.5 kabul edildi.
- Aşama 2 — Beş mevcut smoke testi POM mimarisine taşındı. Headless ve Slow koşuları, Allure ve HTML raporları doğrulandı.
- Aşama 3 — Ürün arama, kategori navigasyonu, filtreleme ve sıralama için 20 yeni test eklendi. Beş smoke testiyle birlikte 25 test doğrulandı.
- Aşama 4 — Kullanıcı kaydı, giriş, oturum yönetimi ve çıkış için 20 yeni test eklendi. Mevcut 25 testle birlikte tam koşu doğrulandı.
- TC001–TC045 için İngilizce [test vaka kataloğu](TEST_CASES.md) oluşturuldu ve README bağlantısı eklendi. Senaryolar, önkoşullar, adımlar, beklenen sonuçlar ve test tasarım teknikleri mevcut kodlardan çıkarıldı. Yürütme durumları kayıtlı 45 başarılı Headless sonucu ve TC042 Slow sonucu ile eşleştirildi.
- Aşama 5 — Sepet ve favoriler için 25 yeni test eklendi. Toplam 70 Headless test ve temsilî TC064 Slow koşusu doğrulandı. Test vaka kataloğu ve RTM TC070'e kadar güncellendi.
- Aşama 6 — Checkout, adres, kargo, yerel çevrimdışı ödeme ve sipariş doğrulaması için 20 yeni test eklendi. Toplam 90 Headless test ve temsilî TC086 Slow koşusu doğrulandı. Test vaka kataloğu ve RTM TC090'a kadar güncellendi.
- Aşama 7 — Ek negatif, sınır, erişim, iş kuralı ve durum geçişi kontrolleri için 18 yeni test eklendi. Toplam 108 Headless test ve temsilî TC100 Slow koşusu doğrulandı. Test vaka kataloğu ve RTM TC108'e kadar güncellendi.

## Doğrulanmış test sonuçları

| Test | Headless | Slow |
| --- | --- | --- |
| TC001 Ana sayfa | Geçti | Geçti |
| TC002 Ürün listesi | Geçti | Geçti |
| TC003 Ürün detayı | Geçti | Geçti |
| TC004 Giriş sayfası | Geçti | Geçti |
| TC005 Boş sepet | Geçti | Geçti |

Aşama 2 doğrulamasında Headless (22,44 saniye) ve Slow (29,11 saniye) koşularında ayrı ayrı 5 başarılı, 0 başarısız. Her koşunun Allure sonuçlarında beş testin de başarılı olduğu ve Allure/HTML raporlarının üretildiği doğrulandı. Aşama 1.5'teki kontrollü hata denemesinde ekran görüntüsü ve hata metni ekleri doğrulanmıştı; ilgili raporlama kodu korundu.

## Aşama 3 senaryo tasarımı

| Grup | Test kimlikleri | Adet | Teknik / beklenen davranış |
| --- | --- | --- | --- |
| Ürün arama | TC006–TC013 | 8 | Tam ve kısmi eşleşme, büyük harf, minimum uzunluğun 2/3/4 karakter sınır analizi (BVA), eşleşmeyen ve boş arama (EP). |
| Kategori navigasyonu | TC014–TC017 | 4 | Computers/Electronics alt kategorileri, Notebooks/Cell phones ürünleri ve gezinme yolu. |
| Ürün filtreleme | TC018–TC021 | 4 | Apple üreticisi, Core i5 işlemci, i7 ve 8 GB kesişimi, uyumsuz Apple ve i7 seçimi ile filtre kaldırma (EP). |
| Ürün sıralama | TC022–TC025 | 4 | Altı notebook'un ad ve sayısal fiyat bakımından artan/azalan sırası. |

Beklentiler yerel mağazadaki örnek ürün adları, fiyatları, kategori yapısı ve arama doğrulamalarından belirlendi. Parametreli senaryolar bağımsız Chrome oturumları ve benzersiz TC kimlikleriyle raporlanıyor.

### Aşama 3 Headless doğrulaması

| Grup | Başarılı | Başarısız |
| --- | ---: | ---: |
| Smoke (Aşama 2) | 5 | 0 |
| Ürün arama | 8 | 0 |
| Kategori navigasyonu | 4 | 0 |
| Ürün filtreleme | 4 | 0 |
| Ürün sıralama | 4 | 0 |
| Toplam | 25 | 0 |

Tam koşu 127,59 saniyede tamamlandı. Allure ve pytest-html sonuçlarında 25 başarılı test doğrulandı. Allure raporunda TC001–TC025 kimliklerinin her biri bir kez bulunuyor. Aşama 2 POM geçişi ve kayıtlı doğrulama sonuçları kontrol edildi.

## Aşama 4 senaryo tasarımı

| Grup | Test kimlikleri | Adet | Teknik / beklenen davranış |
| --- | --- | --- | --- |
| Kullanıcı kaydı | TC026–TC033 | 8 | Parolanın 5/6 ve 64/65 karakter sınırları (BVA), geçersiz e-posta, boş zorunlu alanlar, parola uyuşmazlığı ve mükerrer e-posta (EP). |
| Kullanıcı girişi | TC034–TC041 | 8 | Geçerli giriş, büyük harfli e-posta, hatalı parola, bilinmeyen e-posta, biçimsiz/boş e-posta, boş parola ve hatalı giriş sonrası başarılı deneme (EP). |
| Oturum yönetimi ve çıkış | TC042–TC045 | 4 | Sayfalar arası oturum devamlılığı, çıkışta oturum çerezinin kaldırılması, korumalı sayfanın girişe yönlendirmesi ve Remember me çerezinin süreli olması. |

Yerel mağazada standart kayıt etkin ve parola uzunluğu 6–64 karakter. Her senaryo kendi Chrome oturumunu kullanıyor. Gerekli test hesapları UUID içeren `qa-stage4-...@example.invalid` adresleri ve çalışma anında üretilen parolalarla oluşturuluyor. Kayıt sırasında haber bülteni seçimi kaldırılıyor. Sentetik müşteri kayıtları veritabanında bırakılıyor.

Harici e-posta gönderimini önlemek için yalnızca izole `nop_qa` mağazasındaki `Customer.WelcomeMessage` ve `Reminders.RegistrationFollowUp` şablonları devre dışı bırakıldı; önbelleğin yenilenmesi için mağaza yeniden başlatıldı. CAPTCHA kapalı ve Brevo entegrasyon anahtarları boş. Form ön incelemesinde mağazanın analitik çerezleri görüldüğü için Headless ve Slow test tarayıcılarının dış web erişimi kapatıldı.

### Aşama 4 Headless doğrulaması

| Grup | Başarılı | Başarısız |
| --- | ---: | ---: |
| Mevcut TC001–TC025 | 25 | 0 |
| Kullanıcı kaydı | 8 | 0 |
| Kullanıcı girişi | 8 | 0 |
| Oturum yönetimi ve çıkış | 4 | 0 |
| Toplam | 45 | 0 |

Tam koşu 177,31 saniyede tamamlandı. Allure ve pytest-html raporlarında 45 başarılı test ve Allure'da TC001–TC045 kimliklerinin her birinin tekil olduğu doğrulandı. Başarılı işlemler 12 sentetik test hesabı oluşturdu.

Slow modunda TC042 kayıt, giriş ve oturum geçişleriyle 26,12 saniyede ayrıca başarılı oldu. Ayrı rapor `test-results/phase4-slow/report.html` konumunda. Bu ek koşuyla 13 aşama 4 hesabı oluştu; form ön incelemesinde de bir sentetik deneme hesabı oluşturuldu. Son veritabanı kontrolünde sentetik adreslere ait e-posta kuyruğu ve haber bülteni kayıtları sıfırdı.

## Aşama 5 senaryo tasarımı

| Grup | Test kimlikleri | Adet | Teknik / beklenen davranış |
| --- | --- | ---: | --- |
| Sepete ürün ekleme | TC046–TC051 | 6 | Varsayılan ve seçilen miktar, katalog üzerinden ekleme, tekrar ekleme, farklı ürünler ve zorunlu hediye kartı alanları boşken reddetme (EP). |
| Miktar ve güncelleme | TC052–TC057 | 6 | MacBook miktar sınırları 1/2/3 ve 10.000/10.001 (BVA), sıfır ile satır silme (EP). |
| Sepetten silme | TC058–TC060 | 3 | İki farklı üründen birini silme, son ürünü silme ve çok adetli satırın tamamını kaldırma. |
| Fiyat ve toplam | TC061–TC064 | 4 | Tek adet fiyatı, iki adetlik kademeli fiyat (BVA), farklı satırların ara toplamı ve miktar değişiminden sonra toplamın yeniden hesaplanması. |
| Favoriler | TC065–TC070 | 6 | Ekleme, tekrar ekleme, miktar güncelleme, silme, seçili ürünü miktarıyla aktarma ve seçimsiz aktarım uyarısı (EP). |

Beklentiler yerel mağazanın UI davranışları ve `nop_qa` veritabanındaki salt okunur ürün kurallarıyla doğrulandı. Apple MacBook Pro minimum iki, maksimum 10.000 adet kabul ediyor. Sepet güncellemesinde sınır dışı pozitif miktar reddedilip eski miktar korunuyor, sıfır ise satırı kaldırıyor. Beats Pill Wireless Speaker tek birim için 79,99 dolar, iki birimden başlayan fiyat kademesinde birim başına 19,00 dolar. Misafir sepetinde başlangıçta gösterilen vergi ve kargo sıfır. Favoriden sepete aktarılan seçili satır favorilerden kaldırılıyor, seçilmemiş satırlar korunuyor. Bu kurallar üzerinden gerçek pozitif ve negatif senaryolar seçildi. Hediye kartı eksik bilgi ile eklenemediğinden negatif ekleme için gerçek doğrulama kullanıldı.

### Aşama 5 doğrulaması

| Grup | Başarılı | Başarısız |
| --- | ---: | ---: |
| Mevcut TC001–TC045 | 45 | 0 |
| Sepete ürün ekleme | 6 | 0 |
| Miktar ve güncelleme | 6 | 0 |
| Sepetten silme | 3 | 0 |
| Fiyat ve toplam | 4 | 0 |
| Favoriler | 6 | 0 |
| Toplam | 70 | 0 |

Nihai Headless koşusu 317,08 saniyede tamamlandı. Allure ve pytest-html raporlarında 70 başarılı test ve TC001–TC070 kimliklerinin tekilliği doğrulandı. TC064 Slow koşusu 17,54 saniyede geçti ve ayrı raporu `test-results/phase5-slow-final/report.html` konumunda.

İlk Slow denemesi bildirim çubuğu sepet bağlantısını kapattığı için, ikinci deneme ise toplamların dinamik DOM yenilemesi sırasında Selenium öğesinin geçersizleşmesi nedeniyle başarısız oldu. İki rapor `test-results/phase5-slow/report.html` ve `test-results/phase5-slow-verified/report.html` konumlarında korunuyor. POM bildirimi okuduktan sonra kapatacak ve görünürlük beklemesi Highlighter sırasında yenilenen öğeyi tekrar bulacak şekilde düzeltildi. İlk Headless koşusu bu düzeltme için durduruldu ve tam koşu yeniden yapıldı. Mevcut test dosyaları ile tarayıcının dış ağ izolasyon ayarları korundu. Sentetik adreslere ait e-posta kuyruğu ve bülten kayıtları sıfır olarak doğrulandı.

İlk mağaza erişiminde zaman aşımı yaşandığı için yalnızca izole NopSmoke başlatıcısı yeniden çalıştırıldı. PostgreSQL yerel kümesinde otomatik kurtarma tamamlandı ve mağaza yeniden erişilebilir oldu.

## Aşama 6 senaryo tasarımı

| Grup | Test kimlikleri | Adet | Teknik / beklenen davranış |
| --- | --- | ---: | --- |
| Checkout başlangıcı | TC071–TC074 | 4 | Boş sepet, şartlar onayı, misafir ve kayıtlı müşteri geçişleri (EP). |
| Fatura ve teslimat adresleri | TC075–TC079 | 5 | Zorunlu alanlar, geçersiz e-posta, eksik eyalet, aynı ve ayrı adresler (EP). |
| Kargo ve ödeme yöntemi | TC080–TC083 | 4 | Üç ücretsiz kargo seçeneği, varsayılan ve alternatif seçimler, tek yerel ödeme yöntemi. |
| Sipariş özeti ve oluşturma | TC084–TC088 | 5 | Sepetteki hoparlörün 1/2 adet fiyat kademesi (BVA), kargo değişikliği ve misafir/kayıtlı müşteri yerel siparişleri. |
| Sipariş sonrası | TC089–TC090 | 2 | Kendi sipariş geçmişi, sipariş ve ödeme durumları ile adres, ürün ve toplam doğrulaması. |

Salt okunur ilk incelemede anonim checkout ve tek sayfalı checkout etkin, sepet şartlar onayı zorunlu, kargo sağlayıcısı `Shipping.FixedByWeightByTotal` ve ödeme yöntemleri `Payments.CheckMoneyOrder` ile `Payments.PayPalCommerce` olarak bulundu. PayPal kimlik bilgileri boştu. Check / Money Order eklentisinin çevrimdışı ödeme yöntemi olduğu doğrulandı. Harici ödeme riskini ortadan kaldırmak için yalnızca izole `nop_qa` mağazasında PayPal etkin ödeme listesinden çıkarıldı. Sipariş bildirimleri (OrderPlaced, OrderCancelled), bekleyen sipariş hatırlatmaları ve Send emails zamanlanmış görevi devre dışı bırakıldı. Mevcut kayıt karşılama ve kayıt hatırlatma şablonları da kapalı kaldı. Mağaza yapılandırma önbelleği için yeniden başlatıldı.

Tek ödeme yöntemi olduğunda mağaza ödeme yöntemi seçim ekranını atlayıp Check / Money Order talimatlarına geçiyor. Kargo seçenekleri Ground, Next Day Air ve 2nd Day Air olarak görüntülendi ve üçü de 0,00 dolar. Yerel yöntemle yapılan sentetik inceleme siparişi bekleyen sipariş ve bekleyen ödeme durumunda kaldı. E-posta kuyruğu sıfırdı. `scripts/Assert-CheckoutSafety.ps1` izole kümede ödeme ve e-posta ayarlarını salt okunur doğruluyor. Checkout testleri başlarken ve sipariş onayından önce bu kontrol zorunlu. Siparişler `qa-stage6-order-...@example.invalid` benzersiz müşteri/fatura adresleriyle ayrılıyor ve sentetik kayıtlar inceleme için tutuluyor. Mağazanın gerçek seçim atlama davranışı test edildi; harici ödeme sağlayıcısı için yapay seçim üretilmedi.

İlk form incelemesinde boş adresin tarayıcı uyarısıyla doğrulandığı, sanılan alan içi mesajı vermediği görüldü. Tek ödeme yöntemi nedeniyle ödeme seçim adımı beklemesi de zaman aşımına uğradı. POM gerçek uyarı ve adım atlama davranışına göre oluşturuldu. Güvenlik kontrolünün ilk doğrudan denemesinde Windows PowerShell SQL tanımlayıcılarının tırnaklarını kaldırdı; sorgu standart giriş üzerinden `psql` komutuna aktarılacak şekilde düzeltildi. İlk üç hedefli Headless ve ilk TC086 Slow denemesi ise Python alt sürecinde PowerShell modül yolunun Windows PowerShell ile uyumsuzluğu nedeniyle kurulum hatası verdi. Alt süreç modül yolu varsayılana döndürüldü; `test-results/phase6-check/report.html` ve `test-results/phase6-slow/report.html` ilk hataları içeriyor. Tekrarlanan üç hedefli kontrol 33,66 saniyede, TC086 Slow kontrolü 38,56 saniyede başarılı oldu; raporlar `test-results/phase6-check-verified/report.html` ve `test-results/phase6-slow-verified/report.html` konumlarında.

### Aşama 6 doğrulaması

| Grup | Başarılı | Başarısız |
| --- | ---: | ---: |
| Mevcut TC001–TC070 | 70 | 0 |
| Checkout başlangıcı | 4 | 0 |
| Fatura ve teslimat adresleri | 5 | 0 |
| Kargo ve ödeme yöntemi | 4 | 0 |
| Sipariş özeti ve oluşturma | 5 | 0 |
| Sipariş sonrası | 2 | 0 |
| Toplam | 90 | 0 |

Tam Headless koşusu 536,34 saniyede tamamlandı. Allure ve pytest-html raporlarında 90 başarılı test ve TC001–TC090 kimliklerinin tekilliği doğrulandı. Ayrı TC086 Slow raporu başarılı, ilk kurulum hatalarının raporları korunuyor. Mevcut 70 testin dosyaları ve dış ağ izolasyonu sağlayan tarayıcı ayarları değişmedi.

Son salt okunur veritabanı kontrolünde dört tam koşu siparişi, iki hedefli doğrulama siparişi ve bir inceleme siparişi bulundu. Yedi sentetik siparişin tamamı `Payments.CheckMoneyOrder` ile oluşturulmuş, sipariş ve ödeme durumları beklemede, ödeme tarihi boş. Başlangıçtaki beş siparişle birlikte veritabanında 12 sipariş var. Bekleyen e-posta kuyruğu, sentetik adreslere ait e-posta ve haber bülteni kayıtları sıfır. Son yerel ödeme ve e-posta güvenlik kontrolü başarılı.

## Aşama 7 kapsam analizi ve senaryo tasarımı

Aşama 6 checkout ve sipariş otomasyonu doğrulanmıştı. Önceki 90 testin vaka kataloğu ve RTM eşlemesi incelenerek yeni girdi bölümleri, sipariş sahipliği, miktar kurallarının farklı giriş noktaları ve tamamlanmamış durum geçişleri seçildi.

| Grup | Test kimlikleri | Adet | Kapsam boşluğu ve teknik |
| --- | --- | ---: | --- |
| Girdi doğrulama ve sınır değerler | TC091–TC096 | 6 | Aramada yalnız boşluk ve kenar boşlukları, boşluk içeren ad, büyük harfli mükerrer e-posta (EP). Önceki 5/6 ve 64/65 parola sınırlarını tamamlayan 7 ve 63 (BVA). |
| Geçersiz kullanıcı işlemleri ve erişim | TC097–TC100 | 4 | Misafir sipariş geçmişine erişim, yeni müşterinin boş geçmişi, başka müşterinin yerel siparişine yetkisiz erişim ve mevcut parolanın yanlış olması (EP). |
| Sepet ve iş kuralları | TC101–TC104 | 4 | Ürün detayından ilk eklemede minimum altı miktar (BVA), negatif sepet miktarı (EP) ve 5/10 adetlik fiyat kademeleri (Decision Table). |
| Oturum, durum geçişleri ve toparlanma | TC105–TC108 | 4 | Başarılı parola değişimiyle eski parolanın geçersizleşmesi, misafir sepetinin girişte birleşmesi, hatalı e-posta düzeltildikten sonra checkout ve bekleyen yerel siparişin iptali (State Transition Testing). |

Yerel salt okunur ayar kontrolünde parola sınırları 6–64, Apple MacBook Pro satın alma minimumu iki ve Beats Pill Wireless Speaker fiyat kademeleri 2/5/10 olarak doğrulandı. Form incelemesinde arama teriminin kenar boşlukları temizleniyor, sadece boşluk girildiğinde uzunluk uyarısı gösteriliyor, zorunlu ad alanı boşlukla doldurulamıyor ve büyük harfli mükerrer e-posta reddediliyor. Sipariş geçmişi misafire giriş yönlendirmesi yapıyor ve yeni müşteride `No orders` gösteriyor. Başka kayıtlı müşterinin izole inceleme siparişi detayına erişim giriş sayfasına yönlendirildi. Geçersiz mevcut parola `Old password doesn't match` hatasını gösteriyor. Negatif sepet miktarı satırı değiştirmiyor. Misafir ve kayıtlı sepetin aynı ürün adedi birleşiyor, kendi bekleyen yerel siparişinin iptali `Are you sure?` onayından sonra `Cancelled` durumuna geçiyor. İptal edilen siparişin ödeme durumu beklemede kalıyor.

### Hoparlör fiyat karar tablosu

| Adet koşulu | Birim fiyat ($) | Temsili doğrulama |
| --- | ---: | --- |
| 1 | 79,99 | TC061 |
| 2–4 | 19,00 | TC062 |
| 5–9 | 17,00 | TC103 |
| 10 ve üzeri (ürünün geçerli miktar aralığında) | 15,00 | TC104 |

PayPal devre dışı ve Check / Money Order tek etkin yöntem olarak kaldı. Aşama 7 siparişleri `qa-stage7-order-...@example.invalid` adresleriyle ayrıldı ve sipariş oluşturma/iptal öncesinde mevcut salt okunur güvenlik kontrolü kullanıldı. İnceleme siparişleri ayrı `qa-stage7-probe-...` adresleriyle oluşturuldu. Ön incelemede iki kez bildirim çubuğu tamamen kapanmadan çıkışa tıklama denemesi Selenium tıklama hatası verdi; parola değişiminde POM mevcut bildirim kapatma ve görünmezlik beklemesini kullanıyor. İnceleme siparişlerinden biri beklemede kaldı, diğeri başarıyla iptal edildi. Uygulamanın belirtilen iş kurallarına aykırı davranışı gözlenmedi; negatif miktar uyarısı metni mevcut mağaza davranışı olarak kaydedildi.

Altı hedefli Headless kontrol 56,97 saniyede, yanlış mevcut parola senaryosu TC100 Slow modunda 27,66 saniyede başarılı oldu. Raporlar `test-results/phase7-check/report.html` ve `test-results/phase7-slow/report.html` konumlarına yazıldı. Salt okunur veritabanı kontrolünde Aşama 7'ye ait dört test siparişi (iki hedefli, iki tam koşu) ile iki inceleme siparişi bulundu. Bu altı siparişin üçü beklemede ve üçü iptal edilmiş, ödeme durumlarının tamamı beklemede ve ödeme tarihleri boş. Aşama 6'ya ait 11 sentetik sipariş de beklemede. Yerel olmayan ödeme yöntemi, ödenmiş sentetik sipariş, bekleyen e-posta, sentetik e-posta ve haber bülteni kayıtları sıfır. Son güvenlik kontrolü başarılı.

### Aşama 7 doğrulaması

| Grup | Başarılı | Başarısız |
| --- | ---: | ---: |
| Mevcut TC001–TC090 | 90 | 0 |
| Girdi doğrulama ve sınır değerler | 6 | 0 |
| Geçersiz kullanıcı işlemleri ve erişim | 4 | 0 |
| Sepet ve iş kuralları | 4 | 0 |
| Oturum, durum geçişleri ve toparlanma | 4 | 0 |
| Toplam | 108 | 0 |

Tam Headless koşusu 626,59 saniyede tamamlandı. Allure ve pytest-html raporlarında 108 başarılı test ve TC001–TC108 kimliklerinin tekilliği doğrulandı. Ayrı TC100 Slow ve altı hedefli Headless raporu da başarılı. Önceki 90 test dosyası ve tarayıcı izolasyonu korundu. Uygulama iş kurallarına aykırı bir sonuç saptanmadığı için hata kaydı açılması gerekmedi.

## Ortam ve sunum hazırlığı doğrulaması

- Yalnızca `%LOCALAPPDATA%\NopSmoke\store\Nop.Web.exe` işlemi durduruldu, izole `data` kümesi `pg_ctl -m fast -w stop` ile kapatıldı. 8090 ve 55432 portlarında dinleyici kalmadığı doğrulandı. `Start-Store.ps1` ile iki servis yeniden başladı ve mağaza HTTP 200 döndürdü. Başlatıcı ikinci kez çağrıldığında mevcut süreç korundu.
- Her iki servis yalnızca `127.0.0.1` üzerinde dinliyor. `Assert-CheckoutSafety.ps1` başarılı, etkin tek ödeme yöntemi Check / Money Order, PayPal ve Send emails devre dışı. Bekleyen ve sentetik e-posta kaydı sıfır.
- Selenium Manager `--offline` ile yereldeki ChromeDriver'ı buldu. Chrome ve ChromeDriver `159.0.8154.112` sürümlerinde eşleşiyor. Fiziksel internet bağlantısı kesilmeden çevrimdışı sürücü çözümlemesi doğrulandı.
- Yalnızca TC001–TC005 Headless modunda çalıştırıldı. 19,60 saniyede 5 başarılı, 0 başarısız ve 103 test seçim dışı. Allure ve pytest-html sunum raporları `test-results/presentation-smoke/` altında doğrulandı. Önceki 108 testin ana Allure/HTML raporları ve ham Allure sonuçları SHA-256 ile karşılaştırıldı ve aynı kaldı.
- Başlatma, durdurma, smoke, rapor açma ve kullanıcı tarafından uygulanacak yeniden başlatma/çevrimdışı kontrol adımları [PRESENTATION.md](PRESENTATION.md) dosyasına kaydedildi. Mağaza çalışır durumda bırakıldı.

## Aşama 8.1 — Bağımsız SDET incelemesi düzeltmeleri

`FINAL_REVIEW.md` incelemesindeki H-02, M-08, M-01, M-02, M-03, M-04 ve M-06 ele alındı. Test kimlikleri TC001–TC108 olarak korundu.

| Bulgu | Uygulanan değişiklik |
| --- | --- |
| H-02 | Ortak oturum kapsamlı güvenlik fixture'ı tüm Chrome oturumlarından önce çalışıyor. Ödeme veya e-posta güvenliği doğrulanamazsa tarayıcı kurulumu hata veriyor. Sipariş onayı ve iptali kontrolü tekrarlıyor. |
| M-08 | Mağaza ve PostgreSQL dinleyicileri, yürütülebilir dosya yolları, izole küme PID'si, uygulamanın bağlantı hedefi ve canlı TCP istemci portları `pg_stat_activity` ile eşleştiriliyor. Beklenmeyen etkin çıkış bağlantısı da hata oluşturuyor. |
| M-01 | Sepet, favori, checkout ve sipariş detayları aynı isimli birden fazla ürün satırını hata olarak bildiriyor. Boş sepet/favori için açık boş durum mesajı bekleniyor. |
| M-02 | TC087 ve TC088 pozitif ve iki ekranda eşleşen sipariş numarasını, ayrıca sipariş ve ödeme durumlarını doğruluyor. TC088'deki benzersizlik iddiası kaldırıldı. |
| M-03 | TC031 geçerli sentetik kimlikle iki ayrı eksik parola denemesini doğruluyor. Yerel uygulamada boş parola ve dolu onay alanı eşleşme hatasını, iki boş alan ise onay alanında zorunluluk hatasını veriyor. |
| M-04 | TC090 sipariş numarasını ve tam ürün satırı kümesini miktar, birim fiyat, satır toplamı ve genel toplamla birlikte doğruluyor. |
| M-06 | Tıklama için görünürlük, etkinlik ve tıklamayı engelleyen katman kontrolü; geçersizleşen DOM öğeleri için yeniden bulma; logo için tamamlanmış yükleme ve pozitif doğal genişlik beklemesi eklendi. |

İlk hedefli Headless koşusunda 17 vaka başarılı, beş sipariş vakası güvenlik kontrolünde başarısız oldu (181,74 saniye). nopCommerce sürecinin loopback dışında 443 numaralı porta kurduğu HTTPS bağlantısı nedeniyle kontrol sipariş onayını durdurdu. Bağlantının amacı belirlenmedi. Raporlar `test-results/phase8-1-targeted/` altında korundu. İlk denemenin kaynak manifesti SHA-256 değeri `0B3388F9B347DA140C45E9DDFED4ABA8B9349AE3DAC10A097C41202C740CF844`.

`Start-Store.ps1` yalnızca mağaza sürecine uygulanan HTTP(S) proxy değişkenleri ve loopback istisnalarıyla güncellendi. Mevcut mağaza süreci yeniden başlatıldı. İlk başlatıcı çağrısında Windows PowerShell modül yolu uyumsuzluğu yaşandı, alt süreç için modül yolu temizlendiğinde başlatma ve güvenlik kontrolü başarılı oldu. İzole PostgreSQL dinleyici PID'si değişmedi. Chrome proxy ayarı bağımsız olarak korundu. Sunucu HTTP istemcisinin proxy'yi kullanması ve kontrol anındaki soket gözlemi, firewall düzeyinde ağ izolasyonu garantisi sağlamıyor.

Sentetik yinelenen satır denemesinde sepet/favori, checkout ve sipariş detaylarının üçünün de yinelenen satırları reddettiği doğrulandı. Yanlış PostgreSQL istemci portuyla yapılan kontrollü negatif denemede güvenlik sorgusu hata verdi. Bu kontroller gerçek mağaza ayarlarını değiştirmedi.

İkinci hedefli Headless koşusu 22 başarılı, 0 başarısız, 86 seçim dışı vaka ile 230,41 saniyede tamamlandı. Raporlar `test-results/phase8-1-targeted-retry/` altında. Her yeni yürütmenin `source-manifest.txt` dosyası test edilen Python, PowerShell ve bağımlılık/config dosyalarının Git blob kimliklerini içeriyor. İkinci hedefli koşunun kaynak manifesti SHA-256 değeri `4B84DC8E6F504E04AC1EC7BFDFFD13A53006A9D00ACB0A1CAC4EDA967C750C4C`.

| Doğrulama | Başarılı | Başarısız | Süre | Rapor dizini |
| --- | ---: | ---: | ---: | --- |
| İlk hedefli Headless | 17 | 5 | 181,74 sn | `test-results/phase8-1-targeted/` |
| İkinci hedefli Headless | 22 | 0 | 230,41 sn | `test-results/phase8-1-targeted-retry/` |
| Tam Headless | 108 | 0 | 846,76 sn | `test-results/phase8-1-full/` |
| TC064 Slow | 1 | 0 | 28,65 sn | `test-results/phase8-1-slow/` |

İkinci hedefli, tam Headless ve Slow koşularının kaynak manifestleri birebir aynı. Her dizindeki ham Allure, oluşturulan Allure ve pytest-html sonuçları karşılaştırıldı. Tam koşuda TC001–TC108 tekil ve başarılı. Aşama 7 ana raporları, ham Allure sonuçları ve sunum raporlarından toplam 582 dosyanın SHA-256 değerleri tekrar karşılaştırıldı ve değişmedi.

Son salt okunur veritabanı kontrolünde 26 sentetik siparişin tamamı Check / Money Order yönteminde, ödeme beklemede ve ödeme tarihi boş olarak doğrulandı. E-posta kuyruğundaki toplam kayıt, bekleyen kayıt ve sentetik alıcı kayıt sayıları sıfır. Güvenlik kontrolü başarılı ve PostgreSQL süreci aynı kaldı. Yedi bulgunun istenen teknik kapsamı doğrulandı. Sunucu için firewall düzeyinde dış ağ izolasyonu bu aşamanın kapsamında doğrulanmadı.

## Aşama 8.2 — Portföy ve yayın hazırlığı

- README İngilizce olarak proje amacı, 108 vaka kapsamı, test tasarım teknikleri, POM mimarisi, Aşama 8.1 sonuçları ve sınırlamalarla yeniden düzenlendi.
- H-03 için mevcut izole veritabanından PostgreSQL uyumluluk fonksiyonunun tanımı, uzantılar, loopback ayarları ve ilgili katalog/iş kuralları salt okunur doğrulandı. Kurulumun yeniden oluşturulması [installation.md](installation.md) içinde belgelendi. İkinci temiz bilgisayar kurulumu henüz denenmedi.
- M-05 için RTM'deki 69 gereksinimin yapılandırma, örnek veri veya proje kabul kriteri kaynağı belirtildi. Uygulamaya özgü gözlemlerin regresyon beklentisi olduğu ayrı sütunda kaydedildi. TC102'nin mevcut uyarı metni iş gereksinimi olarak doğrulanmadı.
- L-04 için Aşama 8.1'e ait tam Headless Allure raporunun özet ve modül görünümlerinden iki statik PNG hazırlandı. Bireysel test ayrıntıları, makine adı, kullanıcı dizini ve kimlik bilgileri bu görsellere dahil edilmedi. Önceki raporlar yerelde korundu.
- H-01 ve L-05 için [publication.md](publication.md) dosyasında noreply geçişi, geçmişteki kişisel e-posta metadatasını güvenli biçimde ele alma planı, MIT lisans önerisi ve üçüncü taraf nopCommerce lisansının kapsamı belgelendi. Kalıcı kimlik yapılandırması, geçmiş değişikliği, lisans seçimi ve public geçiş kullanıcı kararını bekliyor.
- Uygulama ve test kodları değişmedi. Aşama 8.1'e ait 108/108 test kanıtı kullanılmaya devam edildi. Sunucu düzeyinde tam ağ izolasyonu doğrulanmadı.

## Aşama 8.3 — Git gizliliği ve MIT lisansı

- Kullanıcı, telif sahibi Fırat Can olarak 2026 tarihli özgün otomasyon kodunu MIT ile lisanslama hakkını doğruladı. MIT lisansı eklendi. Üçüncü taraf nopCommerce, bağımlılıklar ve üçüncü taraf içerik bu lisansın kapsamı dışında açıklandı.
- GitHub noreply adresi yalnızca bu deponun yerel Git yapılandırmasında kalıcı olarak ayarlandı. Etkin author ve committer alanları ile global Git e-posta ayarının değişmediği doğrulandı. GitHub deposu private ve uzak `main` dalında, tag bulunmuyor.
- Başlangıçta 14 commit'in 9'unda kişisel e-posta metadatası, bunlar ve takip eden commit dahil 10 hash değişikliği etkisi belirlendi. Aşama 8.3 yerel hazırlık commit'i eklendiğinde toplam 15 commit ve beklenen 11 hash değişikliği söz konusu. Geçmiş, commit içerikleri, mesajlar ve ebeveyn ilişkilerinin korunacağı yöntem [publication.md](publication.md) içinde belgelendi.
- Tüm erişilebilir 14 başlangıç commit'i ve 109 farklı tarihsel dosya içeriği statik olarak tarandı. Belirlenen kişisel adres dosya içeriğinde veya commit mesajında bulunmadı. Ek gerçek secret, kişisel dizin, hassas dosya veya beklenmeyen e-posta örüntüsü saptanmadı. Bu kontrol mutlak secret yokluğu garantisi sağlamaz. İki rapor PNG'sinde metin/EXIF metadatası bulunmadı.
- Git bundle, özel mailmap, referans envanteri ve doğrulama bilgileri depodan ayrı, kullanıcının yerel AppData alanında erişimi sınırlandırılmış özel yedek dizininde muhafaza edilmek üzere hazırlandı. Bundle ve mailmap dosyaları ile yerel inceleme raporu Git ignore kapsamına alındı.
- Testler yeniden çalıştırılmadı, test ve uygulama kodları değişmedi. İkinci bilgisayar kurulumu ve sunucu düzeyinde tam ağ izolasyonu doğrulanmış değildir. Geçmişi değiştirme, force push ve depoyu public yapma işlemleri ayrı kullanıcı onayı bekliyor.

## Aşama 8.6 — Bağımsız portföy yayını hazırlığı

- Temiz yayın adayı bağımsız Git deposundan hazırlandı. Belgelerin mevcut ve tarihsel sürümlerindeki kişisel metadata içeren geçmişe işaret eden commit kimlikleri ilgili geliştirme aşaması açıklamalarıyla değiştirildi.
- Önceki 15 commit'in mesajları, tarihleri, yazar atıfları ve sıralaması korundu. Yalnızca ilgili Markdown metinleri düzeltildi; MIT lisansı, test kodları ve TC001–TC108 kaynakları aynı kaldı.
- Portföy yayın notları güncellendi. Rapor kanıtı, Aşama 8.1'de doğrulanan 108/108 Headless ve temsilî Slow koşularına ait. Yeni test koşusu yapılmadı.
- Özgün geliştirme deposu ve özel Git yedekleri korundu. İkinci temiz bilgisayarda kurulum, fiziksel offline prova ve sunucu düzeyinde tam ağ izolasyonu henüz doğrulanmadı.

## Komutlar

Depo kökünde PowerShell ile çalıştır.

    powershell -ExecutionPolicy Bypass -File .\scripts\Start-Store.ps1
    powershell -ExecutionPolicy Bypass -File .\scripts\Run-Tests.ps1 -Headless
    powershell -ExecutionPolicy Bypass -File .\scripts\Run-Tests.ps1 -Slow
    Invoke-Item .\allure-report\index.html
    Invoke-Item .\test-results\report.html

Mağaza başlatıcısı açık kalmalı. Test komutları için ikinci terminal kullan.

## Bekleyen görevler ve sınırlamalar

- [ ] Bilgisayarı yeniden başlatıp mağaza ve veritabanı başlatıcısını tekrar doğrula.
- [ ] İnternet bağlantısı yokken mağazanın açılışını, ChromeDriver erişimini ve smoke koşusunu doğrula.
- Yeni bilgisayarda ayrı uygulama ve veritabanı kurulumu gerekiyor.
- Kurulum uyumluluk sorunları ve yerel çözüm installation.md dosyasında belgeli. Kısmi deneme veritabanları korunuyor.
- GitHub özel deposunda `main` dalı yayımlandı. GitHub Actions ilerleyen aşamalara ait.

## Sonraki aşama

Aşama 8.6 bağımsız portföy hazırlığı tamamlandı. Yayın notları ve bilinen sınırlamalar [publication.md](publication.md) içinde açıklanıyor.
