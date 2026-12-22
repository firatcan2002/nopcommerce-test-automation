param([switch]$Headless, [switch]$Slow, [string]$Test)
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
$arguments = @('-m', 'pytest', '-v')
if ($Headless) { $arguments += '--headless' }
if ($Slow) { $arguments += '--slow' }
if ($Test) { $arguments += @('-k', $Test) }
& .\.venv\Scripts\python.exe @arguments
$result = $LASTEXITCODE
if ($result -in 0,1) {
    & .\node_modules\.bin\allure.cmd generate allure-results --clean --single-file -o allure-report
    if ($LASTEXITCODE) { throw 'Allure generation failed.' }
}
exit $result
