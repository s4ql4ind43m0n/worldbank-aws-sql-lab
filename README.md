# World Bank data integration lab on AWS

SQL Server on Amazon EC2 holding a World Bank source database and a warehouse, built to be loaded by SSIS from a second EC2 instance. Educational, non-production. Region: `ap-southeast-2` (Sydney).

```mermaid
flowchart LR
  API[World Bank Open Data API] --> PY[Python loader]
  subgraph VPC[Default VPC, one subnet]
    subgraph SQL[SQL Server EC2]
      PY --> SRC[(WorldBank)]
      DW[(WorldBankDW)]
    end
    SSIS[SSIS EC2]
  end
  SRC -->|extract over 1433| SSIS
  SSIS -->|transform and load| DW
```

## Responsibilities
| Part | Owner | Status |
|---|---|---|
| AWS networking and SQL Server instance | Saqlain | Done |
| Source database and data ingestion | Saqlain | Done |
| Warehouse tables | Saqlain | Done (empty) |
| `etl_user` login | Saqlain | Done |
| SSIS package, SSISDB deployment, execution | Muhammad Ali's part, performed by Saqlain | Done |

## Results
| Check | Result |
|---|---|
| Countries (aggregates excluded) | 217 |
| Indicators | 2 (`NY.GDP.MKTP.CD`, `SP.POP.TOTL`) |
| Indicator values, 2000-2025 | 11,070 (5,428 GDP + 5,642 population) |
| Row count after a second load | 11,070, no duplicates |
| SQL Server authentication | Windows and SQL logins |
| `etl_user` rights (checked by impersonation) | Reads source; reads, inserts, deletes in warehouse; no source insert, no `ALTER`, not sysadmin |
| Password sign-in as `etl_user` from the SSIS server | Works |
| Connection from the SSIS server on 1433 | Works |
| SSIS runs (twice) | Succeeded: 217 countries, 6,811 facts each time |

## Contents
- [Runbook](docs/RUNBOOK.md): reperform the lab from step 1.
- [Configuration](docs/CONFIGURATION.md): AWS and SQL settings, data model.
- [What happened](docs/WHAT_HAPPENED.md): changes, problems and workarounds.
- [Connection strings](docs/CONNECTION_STRINGS.md).
- [SSIS ETL](docs/SSIS.md): design, results and evidence.
- [Reporting](docs/REPORTING.md): dashboard, measures, five case studies and installed BI tools.
- `ssis/`: ETL package builder and run script.
- `sql/`, `scripts/`, `src/`: everything that is run on the server.

No passwords, keys, account identifiers or public addresses are stored in this repository.
