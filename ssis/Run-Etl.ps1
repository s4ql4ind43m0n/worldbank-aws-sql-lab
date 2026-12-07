# Run on the SSIS server as Administrator, in the current PowerShell session:
#   $cat = Get-Credential -UserName SSISDB   -Message 'New SSISDB catalog password'
#   $etl = Get-Credential -UserName etl_user -Message 'Existing etl_user password'
#   .\Run-Etl.ps1 -Catalog $cat -Etl $etl -SourceServer <SQL private IP>
param([pscredential]$Catalog, [pscredential]$Etl,
      [string]$Instance = '.\MEISALI', [Parameter(Mandatory)][string]$SourceServer)
$ErrorActionPreference = 'Stop'
$here = $PSScriptRoot

function Open-Db($db) {
    $c = New-Object System.Data.SqlClient.SqlConnection "Data Source=$Instance;Initial Catalog=$db;Integrated Security=SSPI"
    $c.Open(); $c
}
function Invoke-Db($conn, $sql, $params = @{}) {
    $cmd = $conn.CreateCommand(); $cmd.CommandText = $sql; $cmd.CommandTimeout = 600
    foreach ($k in $params.Keys) { [void]$cmd.Parameters.AddWithValue($k, $params[$k]) }
    $t = New-Object System.Data.DataTable
    $t.Load($cmd.ExecuteReader()); , $t
}

$master = Open-Db master
if ((Invoke-Db $master "SELECT DB_ID('SSISDB') AS id").Rows[0].id -is [DBNull]) {
    [void](Invoke-Db $master "EXEC sp_configure 'clr enabled', 1; RECONFIGURE;")
    # The catalog library needs support files from SSMS and Integration Services.
    $ssms = 'C:\Program Files\Microsoft SQL Server Management Studio 22\Release'
    $dts = 'C:\Program Files\Microsoft SQL Server\170\DTS\Binn'
    Add-Type 'using System;using System.IO;using System.Reflection; public static class Res{public static void On(string d){AppDomain.CurrentDomain.AssemblyResolve+=(s,e)=>{var f=Directory.GetFiles(d,new AssemblyName(e.Name).Name+".dll",SearchOption.AllDirectories); return f.Length>0?Assembly.LoadFrom(f[0]):null;};}}'
    [Res]::On($ssms); [Res]::On($dts)
    $env:PATH += ";$ssms\Common7\IDE"
    [void][Reflection.Assembly]::LoadFrom("$dts\Microsoft.SqlServer.Management.IntegrationServicesEnum.dll")
    [void][Reflection.Assembly]::LoadFrom((Get-ChildItem C:\Windows\Microsoft.NET\assembly\GAC_MSIL\Microsoft.SqlServer.Management.IntegrationServices\*\*.dll).FullName)
    [void][Reflection.Assembly]::LoadFrom("$ssms\Common7\IDE\Microsoft.Data.SqlClient.dll")
    $mc = New-Object Microsoft.Data.SqlClient.SqlConnection "Server=$Instance;Database=master;Integrated Security=True;TrustServerCertificate=True"
    $is = New-Object Microsoft.SqlServer.Management.IntegrationServices.IntegrationServices $mc
    (New-Object Microsoft.SqlServer.Management.IntegrationServices.Catalog($is, 'SSISDB', $Catalog.GetNetworkCredential().Password)).Create()
    'SSISDB catalog created'
}

$names = 'Microsoft.SqlServer.ManagedDTS', 'Microsoft.SqlServer.DTSPipelineWrap', 'Microsoft.SqlServer.DTSRuntimeWrap'
$refs = foreach ($n in $names) {
    Get-ChildItem C:\Windows\Microsoft.NET\assembly -Recurse -Filter "$n.dll" |
        Where-Object { $_.FullName -like '*v4.0_17.*' -and $_.FullName -notlike '*GAC_32*' } | Select-Object -First 1 -ExpandProperty FullName
}
$refs | ForEach-Object { [void][Reflection.Assembly]::LoadFrom($_) }
if (-not ('Etl' -as [type])) { Add-Type -TypeDefinition (Get-Content "$here\PackageBuilder.cs" -Raw) -ReferencedAssemblies $refs }
[Etl]::Build($here, $SourceServer, $Etl.GetNetworkCredential().Password)

$db = Open-Db SSISDB
[void](Invoke-Db $db "IF NOT EXISTS (SELECT 1 FROM catalog.folders WHERE name='WorldBankETL') EXEC catalog.create_folder N'WorldBankETL';")
[void](Invoke-Db $db "EXEC catalog.deploy_project @folder_name=N'WorldBankETL', @project_name=N'WorldBankETL', @project_stream=@p" @{ '@p' = [IO.File]::ReadAllBytes("$here\WorldBankETL.ispac") })
'project deployed'

$run = @"
DECLARE @id BIGINT;
EXEC catalog.create_execution @folder_name=N'WorldBankETL', @project_name=N'WorldBankETL', @package_name=N'WorldBankETL.dtsx', @execution_id=@id OUTPUT;
DECLARE @v SQL_VARIANT = CAST(@pw AS NVARCHAR(128));
EXEC catalog.set_execution_parameter_value @id, 30, N'CM.SRC_WorldBank.Password', @v;
EXEC catalog.set_execution_parameter_value @id, 30, N'CM.TGT_WorldBankDW.Password', @v;
EXEC catalog.set_execution_parameter_value @id, 50, N'SYNCHRONIZED', 1;
EXEC catalog.start_execution @id;
SELECT execution_id, status FROM catalog.executions WHERE execution_id=@id;
"@
$r = (Invoke-Db $db $run @{ '@pw' = $Etl.GetNetworkCredential().Password }).Rows[0]
"execution $($r.execution_id) status $($r.status)  (7 = succeeded)"
if ($r.status -ne 7) {
    (Invoke-Db $db "SELECT TOP 6 LEFT(message, 300) AS m FROM catalog.operation_messages WHERE operation_id=$($r.execution_id) AND message_type=120").Rows | ForEach-Object { $_.m }
}

$v = New-Object System.Data.SqlClient.SqlConnection "Data Source=$SourceServer;Initial Catalog=WorldBankDW;User ID=etl_user;Password=$($Etl.GetNetworkCredential().Password);Encrypt=True;TrustServerCertificate=True"
$v.Open()
(Invoke-Db $v @"
SELECT (SELECT COUNT(*) FROM dw.dim_country) AS dim_rows,
       (SELECT COUNT(*) FROM dw.fact_indicator) AS fact_rows,
       (SELECT COUNT(*) FROM WorldBank.wb.indicator_value WHERE data_year >= 2010) AS expected_fact_rows,
       (SELECT MIN(data_year) FROM dw.fact_indicator) AS first_year,
       (SELECT MAX(data_year) FROM dw.fact_indicator) AS last_year,
       (SELECT MAX(ABS(value_scaled - CASE unit WHEN 'US$ bn' THEN value/1e9 WHEN 'million people' THEN value/1e6 ELSE value END)) FROM dw.fact_indicator) AS max_scale_error
"@) | Format-List
