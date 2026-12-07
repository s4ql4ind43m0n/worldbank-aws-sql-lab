# Configuration

## EC2
| Setting | SQL server | SSIS server |
|---|---|---|
| Name | `worldbank-lab-sql-01` | `SSIS-Server-EC2` |
| Instance type | `m7i-flex.large` (was `c7i-flex.large`) | `m7i-flex.large` |
| OS | Windows Server 2025 | Windows |
| Root volume | 100 GiB gp3, 3000 IOPS, 125 MiB/s, not encrypted | 100 GiB gp3, not encrypted |
| Public address | Elastic IP | none while stopped |
| Termination protection | Enabled | not changed |
| Metadata service | IMDSv2 required | IMDSv2 required |
| IAM role | `AWSEC2RoleforDefaultAWSServiceAccess` | same |
| Key pair | `sql-server-key` | |

## Security groups
| Group | Attached to | Inbound |
|---|---|---|
| `launch-wizard-2` | SQL server | TCP 3389 and TCP 80 from one administrator `/32` |
| `worldbank-lab-sql-sg` | SQL server | TCP 1433 from `launch-wizard-3` only |
| `launch-wizard-3` | SSIS server | RDP |

Both instances share a VPC and subnet, so no VPC peering is needed.

## SQL Server
- SQL Server 2025 (17.0.1000.7), default instance, TCP 1433, dynamic ports off.
- Mixed authentication.
- Windows Firewall: `SQL 1433 from SSIS`, source = SSIS private IP.
- Also present: Analysis Services and Reporting Services. SQL Server Agent is stopped.

## ETL login (`etl_user`)
`SELECT` on schema `wb`; `SELECT`, `INSERT`, `DELETE` on schema `dw`. No server roles, no `db_owner`.

## Data model
Fact grain: one row per country, indicator and year.

```mermaid
erDiagram
  wb_country ||--o{ wb_indicator_value : has
  wb_indicator ||--o{ wb_indicator_value : measures
  dw_dim_country ||--o{ dw_fact_indicator : has
  wb_country { char3 iso3 PK
    nvarchar country_name
    nvarchar region
    nvarchar income_level }
  wb_indicator { varchar indicator_code PK
    nvarchar indicator_name }
  wb_indicator_value { char3 iso3 PK
    varchar indicator_code PK
    smallint data_year PK
    float value }
  dw_dim_country { char3 iso3 PK
    nvarchar country_name
    nvarchar region
    nvarchar income_level }
  dw_fact_indicator { char3 iso3 PK
    nvarchar indicator_name PK
    smallint data_year PK
    float value
    float value_scaled
    nvarchar unit
    datetime load_date }
```
