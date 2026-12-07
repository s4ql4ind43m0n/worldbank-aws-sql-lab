# Prompts for the password; it is passed to sqlcmd in memory and never written to disk.
$secure = Read-Host 'New etl_user password' -AsSecureString
$env:EtlPassword = [Net.NetworkCredential]::new('', $secure).Password
try { sqlcmd -S localhost -E -C -b -W -i "$PSScriptRoot\..\sql\02_etl_login.sql" }
finally { Remove-Item Env:EtlPassword }
