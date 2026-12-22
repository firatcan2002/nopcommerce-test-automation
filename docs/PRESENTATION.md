# Sunum hazırlığı

Komutları projeyi hazırlayan Windows hesabıyla, depo kökünde PowerShell'de çalıştır.

## 1. Mağazayı başlat

İlk terminalde başlatıcıyı çalıştır ve terminali açık bırak.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Start-Store.ps1
```

Tarayıcıdan [yerel mağazayı](http://localhost:8090/) aç. İkinci terminalde güvenlik ve dinleme adreslerini kontrol et.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Assert-CheckoutSafety.ps1
Get-NetTCPConnection -State Listen -LocalPort 8090,55432 |
    Select-Object LocalAddress,LocalPort,OwningProcess
```

Beklenen sonuç `Local checkout safety verified.` ve her iki port için `127.0.0.1`.

## 2. Beş smoke testini çalıştır

İkinci terminalde çalıştır. Bu komutların raporları `test-results/presentation-smoke/` altında üretilir. 108 testlik mevcut ana raporlar ayrı konumda kalır.

```powershell
.\.venv\Scripts\python.exe -m pytest -v -o 'addopts=-ra --strict-markers' -m smoke --headless --html=test-results/presentation-smoke/report.html --self-contained-html --alluredir=test-results/presentation-smoke/allure-results --clean-alluredir
$smokeExit = $LASTEXITCODE
if ($smokeExit -in 0,1) {
    & .\node_modules\.bin\allure.cmd generate test-results/presentation-smoke/allure-results --clean --single-file -o test-results/presentation-smoke/allure-report
    if ($LASTEXITCODE -ne 0) { throw 'Allure raporu oluşturulamadı.' }
}
Write-Output "Smoke exit code: $smokeExit"
```

Beklenen sonuç beş testin başarılı olması (`5 passed`) ve çıkış kodunun `0` olması.

## 3. Raporları aç

```powershell
# Sunum smoke raporları
Invoke-Item .\test-results\presentation-smoke\report.html
Invoke-Item .\test-results\presentation-smoke\allure-report\index.html

# Önceki 108 testlik tam koşu raporları
Invoke-Item .\test-results\report.html
Invoke-Item .\allure-report\index.html
```

## 4. Yerel servisleri durdur

Mağaza başlatıcısının açık olduğu terminalde `Ctrl+C` kullan. Başlatıcı erişilemezse yalnızca izole NopSmoke mağaza işlemini durdur.

```powershell
$storeExe = Join-Path $env:LOCALAPPDATA 'NopSmoke\store\Nop.Web.exe'
Get-Process Nop.Web -ErrorAction SilentlyContinue |
    Where-Object { $_.Path -eq $storeExe } | Stop-Process
```

Mağaza durduktan sonra izole PostgreSQL kümesini durdur ve durumunu kontrol et.

```powershell
$pgCtl = Join-Path $env:ProgramFiles 'PostgreSQL\18\bin\pg_ctl.exe'
$data = Join-Path $env:LOCALAPPDATA 'NopSmoke\data'
& $pgCtl -D $data -m fast -w stop
& $pgCtl -D $data status
Get-NetTCPConnection -State Listen -LocalPort 8090,55432 -ErrorAction SilentlyContinue
```

Beklenen sonuç `pg_ctl: no server running` ve iki portta da dinleyici bulunmaması.

## 5. Kullanıcının uygulayacağı doğrulamalar

- [ ] Bilgisayarı yeniden başlat. Aynı Windows hesabında depoyu aç, 1. adımla mağazayı başlat, yerel erişim ve güvenlik kontrolünü yap. 2. ve 3. adımları uygulayıp beş smoke sonucunu ve raporların açıldığını kontrol et.
- [ ] İnternet bağlantısını kendin kes. Yerel servisleri 4. adımla durdurup 1. adımla yeniden başlat. Yerel ChromeDriver'ı aşağıdaki komutla kontrol et; sonra 2. ve 3. adımları tekrar uygula. İnternet bağlantısı kapalıyken sonuçları kaydet.

```powershell
$manager = '.\.venv\Lib\site-packages\selenium\webdriver\common\windows\selenium-manager.exe'
& $manager --offline --browser chrome --output json
```

Selenium Manager sonucunda `code: 0` görülmeli ve `driver_path` yereldeki ChromeDriver dosyasını göstermeli. Bilgisayar yeniden başlatma ve fiziksel internet kesintisi denemeleri bekliyor.

## Mevcut doğrulama sonucu

- İzole mağaza işlemi ve PostgreSQL kümesi durdurulup mevcut başlatıcı ile yeniden çalıştırıldı. HTTP 200, loopback portları ve güvenlik kontrolü doğrulandı.
- Chrome ve çevrimdışı çözümlenen yerel ChromeDriver sürümü `159.0.8154.112` olarak eşleşti.
- Headless smoke sonucu 5 başarılı, 0 başarısız (19,60 saniye). İki sunum raporunun içeriği doğrulandı. Önceki 108 testin raporları ve ham sonuçları SHA-256 ile kontrol edildi.
