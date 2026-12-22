# Proje ilerlemesi

## Mimari ve teknolojiler

- nopCommerce 5.00.2, http://localhost:8090/ üzerinde çalışıyor.
- PostgreSQL 18.4, 127.0.0.1:55432 üzerinde izole bir küme kullanıyor. Veritabanı nop_qa, 47 yayımlanmış ürün ve 16 kategori içeriyor.
- Uygulama, veritabanı ve DPAPI ile korunan yerel bilgiler %LOCALAPPDATA%\NopSmoke altında. Otomasyon deposu ayrı.
- Python 3.14, Selenium 4.52.0, pytest 9.2.0, Allure 2.46.2 (CLI), allure-pytest 2.16.2 ve pytest-html 4.2.0 kullanılıyor.
- tests/conftest.py bağımsız Chrome oturumları, WebDriverWait, Highlighter ve hata eklerini yönetiyor. tests/test_smoke.py beş senaryoyu içeriyor.

## Tamamlanan aşamalar

- Aşama 1 — Bağımsız Git deposu ve başlangıç otomasyon altyapısı.
- Aşama 1.5 — İzole veritabanı, örnek veriler, gerçek smoke testleri, Slow/Headless ve raporlama doğrulandı.
- RTM ve kurulum bulguları traceability.md ve installation.md dosyalarında kayıtlı.
- Aşama 1.5 kabul edildi. Yeni senaryoların geliştirilmesi bekliyor.

## Doğrulanmış test sonuçları

| Test | Headless | Slow |
| --- | --- | --- |
| TC001 Ana sayfa | Geçti | Geçti |
| TC002 Ürün listesi | Geçti | Geçti |
| TC003 Ürün detayı | Geçti | Geçti |
| TC004 Giriş sayfası | Geçti | Geçti |
| TC005 Boş sepet | Geçti | Geçti |

Önceki Headless ve Slow koşularında ayrı ayrı 5 başarılı, 0 başarısız. Son kayıtlı Allure sonuçları da 5 başarılı gösteriyor. Kontrollü hata denemesinde ekran görüntüsü ve hata metni ekleri doğrulandı.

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

Bekleyen ortam provalarından sonra kayıt ve kimlik doğrulama gereksinimlerini belirle. RTM'yi genişlet ve sınır değerleri, eşdeğer bölümler, karar tablosu, durum geçişleri ve parametreli test verilerini planla. Testleri küçük doğrulanabilir gruplarla geliştir.
