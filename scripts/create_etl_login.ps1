# Prompts for the password; it is passed to sqlcmd in memory and never written to disk.
$cred = Get-Credential -UserName etl_user -Message 'Type a new etl_user password'
$env:EtlPassword = $cred.GetNetworkCredential().Password
try { sqlcmd -S localhost -E -C -b -W -i "$PSScriptRoot\..\sql\02_etl_login.sql" }
finally { Remove-Item Env:EtlPassword }
