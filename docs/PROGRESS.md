# Proje ilerlemesi

## Mimari ve teknolojiler

- nopCommerce 5.00.2, http://localhost:8090/ üzerinde çalışıyor.
- PostgreSQL 18.4, 127.0.0.1:55432 üzerinde izole bir küme kullanıyor. Veritabanı nop_qa, 47 yayımlanmış ürün ve 16 kategori içeriyor.
- Uygulama, veritabanı ve DPAPI ile korunan yerel bilgiler %LOCALAPPDATA%\NopSmoke altında. Otomasyon deposu ayrı.
- Python 3.14, Selenium 4.52.0, pytest 9.2.0, Allure 2.46.2 (CLI), allure-pytest 2.16.2 ve pytest-html 4.2.0 kullanılıyor.
- Page Object Model (POM) kullanılıyor. `pages/base_page.py` ortak WebDriverWait, görünürlük, tıklama, metin okuma ve Highlighter işlemlerini yönetiyor.
- `HomePage`, `ProductPage`, `LoginPage` ve `CartPage` kendi sayfa seçicilerini ve etkileşimlerini içeriyor. Sayfa geçişlerinde aynı Chrome oturumu ve Highlighter kullanılıyor.
- `tests/conftest.py` bağımsız Chrome oturumlarını, çalıştırma seçeneklerini, `home` fixture'ını ve hata eklerini yönetiyor. `tests/test_smoke.py` beş senaryoyu ve doğrulamaları içeriyor.

## Tamamlanan aşamalar

- Aşama 1 — Bağımsız Git deposu ve başlangıç otomasyon altyapısı.
- Aşama 1.5 — İzole veritabanı, örnek veriler, gerçek smoke testleri, Slow/Headless ve raporlama doğrulandı.
- RTM ve kurulum bulguları traceability.md ve installation.md dosyalarında kayıtlı.
- Aşama 1.5 kabul edildi.
- Aşama 2 — Beş mevcut smoke testi POM mimarisine taşındı. Headless ve Slow koşuları, Allure ve HTML raporları doğrulandı.

## Doğrulanmış test sonuçları

| Test | Headless | Slow |
| --- | --- | --- |
| TC001 Ana sayfa | Geçti | Geçti |
| TC002 Ürün listesi | Geçti | Geçti |
| TC003 Ürün detayı | Geçti | Geçti |
| TC004 Giriş sayfası | Geçti | Geçti |
| TC005 Boş sepet | Geçti | Geçti |

Aşama 2 doğrulamasında Headless (22,44 saniye) ve Slow (29,11 saniye) koşularında ayrı ayrı 5 başarılı, 0 başarısız. Her koşunun Allure sonuçlarında beş testin de başarılı olduğu ve Allure/HTML raporlarının üretildiği doğrulandı. Aşama 1.5'teki kontrollü hata denemesinde ekran görüntüsü ve hata metni ekleri doğrulanmıştı; ilgili raporlama kodu korundu.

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
- GitHub Actions ve GitHub yayını ilerleyen aşamalara ait.

## Sonraki aşama

Aşama 2 tamamlandı. Bekleyen ortam provalarından sonra kayıt ve kimlik doğrulama gereksinimlerini belirle. RTM'yi genişlet ve sınır değerleri, eşdeğer bölümler, karar tablosu, durum geçişleri ve parametreli test verilerini planla. Testleri küçük doğrulanabilir gruplarla geliştir.
