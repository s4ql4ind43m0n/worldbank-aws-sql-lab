# Concept: extending the warehouse

> **Everything on this page is a design concept with simulated data.** These tables were not created on the servers, these dashboards are drawings rather than Power BI screenshots, and none of the numbers are World Bank figures.

## Model
```mermaid
erDiagram
  dim_region ||--o{ fact_trade : by
  dim_region ||--o{ fact_health : by
  dim_region ||--o{ fact_digital : by
  dim_year ||--o{ fact_trade : in
  dim_year ||--o{ fact_health : in
  dim_year ||--o{ fact_digital : in
```

| Table | Grain | Simulated rows | Measures |
|---|---|---:|---|
| `fact_trade` | region, year | 112 | exports and imports, % of GDP |
| `fact_health` | region, year | 112 | life expectancy, health spending |
| `fact_digital` | region, year | 112 | internet users, electricity access |

## Dashboards
![Concept trade dashboard with simulated data](concept/trade.svg)
![Concept health dashboard with simulated data](concept/health.svg)
![Concept digital and energy access dashboard with simulated data](concept/digital.svg)

## Regenerate
```bash
python3 extension/simulate.py
```
Table definitions: [`extension/schema_concept.sql`](../extension/schema_concept.sql).

## To make it real
Add the matching World Bank indicators to the Python loader, extend the SSIS package, replace the simulated CSVs and build the pages in Power BI.
