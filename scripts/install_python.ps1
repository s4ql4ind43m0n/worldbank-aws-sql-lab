# Downloads Python from python.org, checks the signature, installs it and the packages.
$ProgressPreference = 'SilentlyContinue'
$version = '3.13.17'
Invoke-WebRequest "https://www.python.org/ftp/python/$version/python-$version-amd64.exe" -OutFile python.exe -UseBasicParsing
$sig = Get-AuthenticodeSignature .\python.exe
if ($sig.Status -ne 'Valid' -or $sig.SignerCertificate.Subject -notlike '*Python Software Foundation*') { throw 'Bad installer signature' }
Start-Process .\python.exe '/quiet InstallAllUsers=1 PrependPath=1 Include_test=0' -Wait
& 'C:\Program Files\Python313\python.exe' -m pip install requests pyodbc
