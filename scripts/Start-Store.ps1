$ErrorActionPreference = 'Stop'
& "$PSScriptRoot\Start-Database.ps1"
$state = Join-Path $env:LOCALAPPDATA 'NopSmoke'
$store = Join-Path $state 'store'
if (Get-Process Nop.Web -ErrorAction SilentlyContinue | Where-Object Path -eq "$store\Nop.Web.exe") {
    Write-Host 'Store process already running. Open http://localhost:8090/'
    return
}
$env:ASPNETCORE_URLS = 'http://127.0.0.1:8090'
$env:ASPNETCORE_ENVIRONMENT = 'Production'
$secret = Get-Content "$state\storedb.dpapi" -Raw | ConvertTo-SecureString
$old = $env:PGPASSWORD
Push-Location $store
try {
    $env:PGPASSWORD = [Net.NetworkCredential]::new('', $secret).Password
    & .\Nop.Web.exe
    if ($LASTEXITCODE) { throw 'Store process exited with an error.' }
} finally {
    $env:PGPASSWORD = $old
    Pop-Location
}
