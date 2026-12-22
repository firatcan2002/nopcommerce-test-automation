$ErrorActionPreference = 'Stop'
$state = Join-Path $env:LOCALAPPDATA 'NopSmoke'
$bin = Join-Path $env:ProgramFiles 'PostgreSQL\18\bin'
if (!(Test-Path (Join-Path $state 'data\PG_VERSION'))) {
    throw 'The isolated NopSmoke database cluster is required.'
}

function Get-LocalListener($Port) {
    $listeners = @(Get-NetTCPConnection -State Listen -LocalPort $Port)
    if ($listeners.Count -ne 1 -or $listeners[0].LocalAddress -ne '127.0.0.1') {
        throw "Expected a single IPv4 loopback listener on port $Port."
    }
    return $listeners[0].OwningProcess
}

$storePid = Get-LocalListener 8090
$databasePid = Get-LocalListener 55432
$clusterPid = [int](Get-Content (Join-Path $state 'data\postmaster.pid') -TotalCount 1)
if ((Get-Process -Id $storePid).Path -ne (Join-Path $state 'store\Nop.Web.exe') -or
    (Get-Process -Id $databasePid).Path -ne (Join-Path $bin 'postgres.exe') -or
    $databasePid -ne $clusterPid) {
    throw 'The expected NopSmoke store and database processes must own the local ports.'
}

$config = Get-Content (Join-Path $state 'store\App_Data\appsettings.json') -Raw | ConvertFrom-Json
$connection = [System.Data.Common.DbConnectionStringBuilder]::new()
$connection.set_ConnectionString([string]$config.ConnectionStrings.ConnectionString)
if ($config.ConnectionStrings.DataProvider -ne 'postgresql' -or
    $connection['Host'] -ne '127.0.0.1' -or $connection['Port'] -ne '55432' -or
    $connection['Database'] -ne 'nop_qa' -or $connection['Username'] -ne 'nop_store') {
    throw 'The store configuration must target the isolated PostgreSQL database.'
}

# Match the live store's client sockets to PostgreSQL sessions in the safety query.
$connections = @(Get-NetTCPConnection -OwningProcess $storePid -State Established)
$databaseConnections = @($connections | Where-Object {
    $_.LocalAddress -eq '127.0.0.1' -and $_.RemoteAddress -eq '127.0.0.1' -and $_.RemotePort -eq 55432
})
if (!$databaseConnections.Count) {
    throw 'No established store connection to the isolated PostgreSQL listener.'
}
$otherConnections = @($connections | Where-Object {
    $_.LocalPort -ne 8090 -and $_ -notin $databaseConnections -and
    !($_.RemoteAddress -eq '127.0.0.1' -and $_.RemotePort -eq 8090)
})
if ($otherConnections.Count) {
    throw 'The store has an unexpected established outbound connection.'
}
$clientPorts = @($databaseConnections | Select-Object -ExpandProperty LocalPort -Unique)
$portList = $clientPorts -join ','

$previousPassword = $env:PGPASSWORD
try {
    $secret = Get-Content "$state\storedb.dpapi" -Raw | ConvertTo-SecureString
    $env:PGPASSWORD = [Net.NetworkCredential]::new('', $secret).Password
    $query = @'
SELECT CASE WHEN
    (SELECT count(DISTINCT client_port) FROM pg_stat_activity
        WHERE client_addr = '127.0.0.1' AND client_port IN (__CLIENT_PORTS__)
        AND datname = current_database() AND usename = current_user) = __PORT_COUNT__
    AND EXISTS (SELECT 1 FROM "Setting" WHERE lower("Name") = 'paymentsettings.activepaymentmethodsystemnames' AND "Value" = 'Payments.CheckMoneyOrder')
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
    $query = $query.Replace('__CLIENT_PORTS__', $portList).Replace('__PORT_COUNT__', [string]$clientPorts.Count)
    $result = $query | & "$bin\psql.exe" -X -w -h 127.0.0.1 -p 55432 -U nop_store -d nop_qa -At -v ON_ERROR_STOP=1
    if ($LASTEXITCODE -or $result -ne 'safe') {
        throw 'Store database identity or offline payment and email safety checks failed.'
    }
    if ((Get-LocalListener 8090) -ne $storePid -or (Get-LocalListener 55432) -ne $databasePid) {
        throw 'Local listener ownership changed during the safety check.'
    }
    Write-Output 'Local checkout safety verified.'
} finally {
    $env:PGPASSWORD = $previousPassword
}
