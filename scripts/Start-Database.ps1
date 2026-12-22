$ErrorActionPreference = 'Stop'
$state = Join-Path $env:LOCALAPPDATA 'NopSmoke'
$data = Join-Path $state 'data'
$bin = Join-Path $env:ProgramFiles 'PostgreSQL\18\bin'
if (!(Test-Path "$data\PG_VERSION")) { throw 'Project cluster is missing.' }
& "$bin\pg_ctl.exe" -D $data status | Out-Null
if ($LASTEXITCODE -ne 0) {
    & "$bin\pg_ctl.exe" -D $data -l "$state\postgres.log" -w start
    if ($LASTEXITCODE) { throw 'Database failed to start.' }
}
$old = $env:PGPASSWORD
try {
    $secret = Get-Content "$state\storedb.dpapi" -Raw | ConvertTo-SecureString
    $env:PGPASSWORD = [Net.NetworkCredential]::new('', $secret).Password
    $ok = & "$bin\psql.exe" -X -w -h 127.0.0.1 -p 55432 -U nop_store -d nop_qa -Atc 'SELECT 1'
    if ($LASTEXITCODE -or $ok -ne '1') { throw 'Database check failed.' }
    Write-Host 'Local database ready.'
} finally {
    $env:PGPASSWORD = $old
}
