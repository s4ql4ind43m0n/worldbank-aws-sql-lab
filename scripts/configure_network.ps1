# Run on the SQL server as Administrator. Restarts SQL Server.
param([Parameter(Mandatory)][string]$SsisPrivateIp)

$r = 'HKLM:\SOFTWARE\Microsoft\Microsoft SQL Server\MSSQL17.MSSQLSERVER\MSSQLServer'  # MSSQL17 = SQL Server 2025
Set-ItemProperty $r LoginMode 2    # Windows and SQL Server authentication
$dependents = Get-Service MSSQLSERVER -DependentServices | Where-Object Status -eq Running
Restart-Service MSSQLSERVER -Force
$dependents | Start-Service
if (-not (Get-NetFirewallRule -DisplayName 'SQL 1433 from SSIS' -ErrorAction SilentlyContinue)) {
    New-NetFirewallRule -DisplayName 'SQL 1433 from SSIS' -Direction Inbound -Protocol TCP `
        -LocalPort 1433 -RemoteAddress $SsisPrivateIp -Action Allow | Out-Null
}
