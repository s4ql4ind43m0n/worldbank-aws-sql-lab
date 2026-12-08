<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/hero-dark.svg">
  <img src="docs/assets/hero-light.svg" width="100%" alt="World Bank Data Warehouse: from a public API to published reports on two AWS servers.">
</picture>

# World Bank Data Warehouse on AWS

![SQL Server 2025](https://img.shields.io/badge/SQL%20Server-2025-2a78d6)
![SSIS](https://img.shields.io/badge/ETL-SSIS-6d28d9)
![Python](https://img.shields.io/badge/ingestion-Python-3776AB)
![Power BI Report Server](https://img.shields.io/badge/reports-Power%20BI%20Report%20Server-9a6700)
![Amazon EC2](https://img.shields.io/badge/cloud-Amazon%20EC2-0f766e)

GDP and population data from the **World Bank Open Data API** lands in a **SQL Server** source database through a rerunnable **Python** loader, is filtered and scaled by an **SSIS** package on a second **EC2** server into a **warehouse**, and is served from **Power BI Report Server** as a dashboard, five case studies and a country report.

**Stage:** lab demonstration, built and run on 8 December 2026 in `ap-southeast-2`. Not a production system. The reports run on the SQL server itself and are not publicly reachable.

**Whole project in one file:** [World_Bank_Project_Complete.pdf](docs/World_Bank_Project_Complete.pdf) (36 pages).

## Contents
- [Reports](#reports)
- [Case studies](#case-studies)
- [Architecture](#architecture)
- [Data model and measures](#data-model-and-measures)
- [Verified results](#verified-results)
- [Business report](#business-report)
- [Reproduce it](#reproduce-it)
- [Repository structure](#repository-structure)
- [Design decisions](#design-decisions)
- [Known limitations](#known-limitations)
- [Roadmap](#roadmap)

## Reports

**Dashboard, measures page:** four DAX measures, GDP by region and a year filter.

![Power BI dashboard in Report Server showing four measure cards and GDP by region for 2024](docs/evidence/powerbi-measures-page.png)

**Case study 03, Pakistan and neighbours:** GDP per person with the underlying table.

![Paginated report comparing GDP per person across seven countries](docs/evidence/case-study-pakistan.png)

**Country report:** pick a country to see GDP and population by year.

![WorldBank Indicators report for Pakistan with a column chart and yearly table](docs/evidence/web-report.png)

<details>
<summary><b>More screenshots:</b> report portal, case study folder, dashboard page 1</summary>

<br>

![Report Server home with the dashboard, the country report and the Case Studies folder](docs/evidence/portal-home.png)

![Case Studies folder with five paginated reports](docs/evidence/case-studies-folder.png)

Dashboard page 1 while being built in Power BI Desktop, filtered to Albania:

![GDP and population by year with a country slicer](docs/evidence/powerbi-dashboard.png)

</details>

## Case studies

Figures are for 2024 unless stated, in current US dollars.

| # | Question | Finding |
|---|---|---|
| 01 | Which economies are largest? | United States US$29.3 trillion, then China US$18.7 trillion |
| 02 | How is world output shared between regions? | North America (28.5%) and East Asia & Pacific (28.4%) are almost level |
| 03 | How does income per person in Pakistan compare? | Pakistan US$1,479, India US$2,592, China US$13,293 |
| 04 | How hard did 2020 hit the 15 largest economies? | 14 shrank; by 2021 only Brazil and Japan were still below 2019 |
| 05 | Who leads on income per person? | Ireland, Switzerland, Singapore (at least 1 million people) |

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/chart-regions-dark.svg">
  <img src="docs/assets/chart-regions-light.svg" width="100%" alt="GDP by region in 2024, US$ trillion: North America 31.6, East Asia and Pacific 31.4, Europe and Central Asia 29.3, Latin America 6.9, Middle East group 5.1, South Asia 4.4, Sub-Saharan Africa 2.0.">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/chart-covid-dark.svg">
  <img src="docs/assets/chart-covid-light.svg" width="100%" alt="Change in GDP from 2019 to 2020 for the 15 largest economies: Brazil minus 21.2 percent is the largest fall; China grew 3.0 percent.">
</picture>

## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/architecture-dark.svg">
  <img src="docs/assets/architecture-light.svg" width="100%" alt="World Bank API, Python loader, WorldBank source database, SSIS package on a second server, WorldBankDW warehouse, Power BI Report Server.">
</picture>

ETL control and data flow:

```mermaid
flowchart LR
  A[Clear fact, then dimension] --> B[Load dim_country]
  B --> C[Read indicator values]
  C --> D{Year 2010 or later?}
  D -->|no| X[Discard]
  D -->|yes| E[Look up indicator name]
  E --> F[Scale value, add unit and load date]
  F --> G[(fact_indicator)]
```

## Data model and measures

Fact grain: one row per country, indicator and year.

| Table | Rows | Holds |
|---|---:|---|
| `wb.country` | 217 | Countries, aggregates excluded |
| `wb.indicator` | 2 | `NY.GDP.MKTP.CD`, `SP.POP.TOTL` |
| `wb.indicator_value` | 11,070 | Raw values, 2000-2025 |
| `dw.dim_country` | 217 | Country, region, income level |
| `dw.fact_indicator` | 6,811 | Scaled values, 2010-2025 |

- **SQL view** [`dw.v_country_year`](sql/04_measures_view.sql): GDP per person, GDP and population growth, GDP rank.
- **DAX measures:** total GDP, total population, GDP per person, countries reporting ([definitions](docs/REPORTING.md#in-power-bi-dax)).

## Verified results

| Check | Result |
|---|---|
| Second Python load | 11,070 rows, no duplicates |
| SSIS package, run twice | Succeeded both times: 217 countries, 6,811 facts |
| Fact rows against source rows from 2010 | 6,811 = 6,811 |
| Largest scaling error | 0 |
| `etl_user` rights, checked by impersonation | Reads source; reads, inserts, deletes in warehouse; no source insert, no `ALTER`, not sysadmin |
| Password found in SSIS package files | No |

![Output of the second SSIS run showing success and matching row counts](docs/evidence/ssis-run.png)

## Business report

A 17-page report on the world economy, Pakistan, trade, health and digital access, with commentary on every page: [download the PDF](docs/business-report/World_Economy_Report.pdf). It is built by [`business_report/build.py`](business_report/build.py) from World Bank API data; the trade, health and access figures are not yet in the warehouse ([build plan](docs/BUILD_SPEC.md)).

![Executive summary page](docs/business-report/page-02.png)

<details>
<summary><b>More pages</b></summary>

<br>

![Report page 4](docs/business-report/page-04.png)

![Report page 5](docs/business-report/page-05.png)

![Report page 7](docs/business-report/page-07.png)

![Report page 8](docs/business-report/page-08.png)

![Report page 9](docs/business-report/page-09.png)

![Report page 14](docs/business-report/page-14.png)

![Report page 15](docs/business-report/page-15.png)

![Report page 16](docs/business-report/page-16.png)

</details>

## Reproduce it

You need an AWS account and two Windows EC2 instances with SQL Server. Follow the [runbook](docs/RUNBOOK.md) from step 1. EC2 instances cost money while running.

| Document | Covers |
|---|---|
| [Runbook](docs/RUNBOOK.md) | Step-by-step rebuild |
| [Configuration](docs/CONFIGURATION.md) | AWS, security groups, SQL settings, ER diagram |
| [SSIS ETL](docs/SSIS.md) | Package design and run results |
| [Reporting](docs/REPORTING.md) | Dashboard, measures, case studies |
| [Connection strings](docs/CONNECTION_STRINGS.md) | Templates with placeholders |
| [What happened](docs/WHAT_HAPPENED.md) | Problems and workarounds |

## Repository structure

```text
src/       Python loader for the World Bank API
sql/       schema, ETL login, validation, measures view
ssis/      package builder (C#) and run script
report/    scripts that publish the paginated reports
scripts/   server setup (network, Python, ETL login)
docs/      guides, screenshots and graphics
business_report/  report builder and its data
extension/ table definitions for the next phase (not deployed)
```

## Design decisions

- **Full refresh** of the warehouse: the data is small and a rerun gives the same result.
- **SSIS package generated in code**, because Visual Studio was not installed. The package can be rebuilt from the repository.
- **Least privilege:** SQL port 1433 is open only to the SSIS server, and `etl_user` gets only the rights the load needs.
- **No secrets in Git:** passwords are supplied at run time; the repository holds no keys, account identifiers or public addresses.

## Known limitations

- Self-signed certificates, unencrypted disks, no backup plan.
- The dashboard imports a copy of the data and has no scheduled refresh.
- "Growth" is in current US dollars, so it includes inflation and exchange-rate movement.
- The publishing scripts' commands were run interactively; the script files have not been run end to end.
- No automated tests or CI, and no Analysis Services model.

## Roadmap

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/status-dark.svg">
  <img src="docs/assets/status-light.svg" width="100%" alt="Built and pending work">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/plan-dark.svg">
  <img src="docs/assets/plan-light.svg" width="100%" alt="Six implementation steps for trade, health and digital access, not started">
</picture>

Target tables and indicator codes: [build plan](docs/BUILD_SPEC.md).

- [x] Source database and Python ingestion
- [x] SSIS ETL into the warehouse
- [x] Dashboard, DAX measures and case studies
- [ ] Trade, health and digital facts in the warehouse ([build plan](docs/BUILD_SPEC.md))
- [ ] Scheduled ETL and dashboard refresh
- [ ] Encrypted disks, trusted certificates and backups
- [ ] Analysis Services model
- [ ] Comparison build with AWS Glue or Amazon Redshift

## About

Built by [Syed Saqlain Raza Shah Bukhari](https://github.com/s4ql4ind43m0n). I completed the whole lab, including the SSIS part originally assigned to a lab partner. Data: [World Bank Open Data](https://data.worldbank.org/) (CC BY 4.0).
