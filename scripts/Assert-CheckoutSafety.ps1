$ErrorActionPreference = 'Stop'
$state = Join-Path $env:LOCALAPPDATA 'NopSmoke'
$bin = Join-Path $env:ProgramFiles 'PostgreSQL\18\bin'
if (!(Test-Path (Join-Path $state 'data\PG_VERSION'))) {
    throw 'The isolated NopSmoke database cluster is required.'
}

$previousPassword = $env:PGPASSWORD
try {
    $secret = Get-Content "$state\storedb.dpapi" -Raw | ConvertTo-SecureString
    $env:PGPASSWORD = [Net.NetworkCredential]::new('', $secret).Password
    $query = @'
SELECT CASE WHEN
    EXISTS (SELECT 1 FROM "Setting" WHERE lower("Name") = 'paymentsettings.activepaymentmethodsystemnames' AND "Value" = 'Payments.CheckMoneyOrder')
    AND NOT EXISTS (SELECT 1 FROM "Setting" WHERE lower("Name") = 'paymentsettings.activepaymentmethodsystemnames' AND "Value" <> 'Payments.CheckMoneyOrder')
    AND EXISTS (SELECT 1 FROM "ScheduleTask" WHERE "Name" = 'Send emails' AND NOT "Enabled")
    AND NOT EXISTS (SELECT 1 FROM "ScheduleTask" WHERE "Name" = 'Send emails' AND "Enabled")
    AND NOT EXISTS (SELECT 1 FROM "MessageTemplate" WHERE "IsActive" AND (
        "Name" LIKE 'OrderPlaced.%' OR "Name" LIKE 'OrderCancelled.%' OR "Name" LIKE 'Reminders.PendingOrderFollowUp%' OR
        "Name" IN ('Customer.WelcomeMessage', 'Reminders.RegistrationFollowUp')))
    AND NOT EXISTS (SELECT 1 FROM "Setting" WHERE lower("Name") IN (
        'paypalcommercesettings.clientid', 'paypalcommercesettings.secretkey',
        'brevosettings.apikey', 'brevosettings.smtpkey', 'brevosettings.marketingautomationkey') AND trim("Value") <> '')
THEN 'safe' ELSE 'unsafe' END;
'@
    $result = $query | & "$bin\psql.exe" -X -w -h 127.0.0.1 -p 55432 -U nop_store -d nop_qa -At -v ON_ERROR_STOP=1
    if ($LASTEXITCODE -or $result -ne 'safe') {
        throw 'Checkout requires the isolated offline Check / Money Order method and disabled outbound email.'
    }
    Write-Output 'Local checkout safety verified.'
} finally {
    $env:PGPASSWORD = $previousPassword
}
