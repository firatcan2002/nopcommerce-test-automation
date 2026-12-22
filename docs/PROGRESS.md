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
- `tests/test_smoke.py`, `tests/test_search.py`, `tests/test_catalog.py` ve `tests/test_auth.py` toplam 45 senaryoyu içeriyor.

## Tamamlanan aşamalar

- Aşama 1 — Bağımsız Git deposu ve başlangıç otomasyon altyapısı.
- Aşama 1.5 — İzole veritabanı, örnek veriler, gerçek smoke testleri, Slow/Headless ve raporlama doğrulandı.
- RTM ve kurulum bulguları traceability.md ve installation.md dosyalarında kayıtlı.
- Aşama 1.5 kabul edildi.
- Aşama 2 — Beş mevcut smoke testi POM mimarisine taşındı. Headless ve Slow koşuları, Allure ve HTML raporları doğrulandı.
- Aşama 3 — Ürün arama, kategori navigasyonu, filtreleme ve sıralama için 20 yeni test eklendi. Beş smoke testiyle birlikte 25 test doğrulandı.
- Aşama 4 — Kullanıcı kaydı, giriş, oturum yönetimi ve çıkış için 20 yeni test eklendi. Mevcut 25 testle birlikte tam koşu doğrulandı.
- TC001–TC045 için İngilizce [test vaka kataloğu](TEST_CASES.md) oluşturuldu ve README bağlantısı eklendi. Senaryolar, önkoşullar, adımlar, beklenen sonuçlar ve test tasarım teknikleri mevcut kodlardan çıkarıldı. Yürütme durumları kayıtlı 45 başarılı Headless sonucu ve TC042 Slow sonucu ile eşleştirildi.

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

Aşama 4 tamamlandı. Bekleyen ortam provaları ve sonraki özellik grubu için kullanıcı yönlendirmesi bekleniyor. Gelecek aşamaların gereksinimleri, RTM ve test tasarım teknikleri kullanıcı yönlendirmesiyle genişletilecek.
