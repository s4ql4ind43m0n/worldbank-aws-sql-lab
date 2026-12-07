# Connection strings

Passwords and addresses are placeholders. Never commit the real values.

## SSIS connection managers (OLE DB)
Defined in [`ssis/PackageBuilder.cs`](../ssis/PackageBuilder.cs).

`SRC_WorldBank`
```text
Data Source=<SQL private IP>;Initial Catalog=WorldBank;Provider=MSOLEDBSQL19.1;User ID=etl_user;Password=<password>;Use Encryption for Data=Mandatory;Trust Server Certificate=True;
```

`TGT_WorldBankDW`
```text
Data Source=<SQL private IP>;Initial Catalog=WorldBankDW;Provider=MSOLEDBSQL19.1;User ID=etl_user;Password=<password>;Use Encryption for Data=Mandatory;Trust Server Certificate=True;
```

## ADO.NET (used by the validation query in `ssis/Run-Etl.ps1`)
```text
Data Source=<SQL private IP>;Initial Catalog=WorldBankDW;User ID=etl_user;Password=<password>;Encrypt=True;TrustServerCertificate=True
```

## ODBC (Python loader, on the SQL server, Windows authentication)
```text
DRIVER={ODBC Driver 18 for SQL Server};SERVER=localhost;DATABASE=WorldBank;Trusted_Connection=yes;TrustServerCertificate=yes
```

## Evidence status
| String | Status |
|---|---|
| ODBC | Used for the load: 11,070 values written |
| OLE DB (SSIS) | Used by two successful package runs: 6,811 facts loaded |
| ADO.NET | Used for the sign-in test and validation query |

`TrustServerCertificate` accepts the server's self-signed certificate. That is acceptable for this lab, not for production.
