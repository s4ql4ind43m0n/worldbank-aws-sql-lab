# Build plan: next phase

Status: **planned**. The business report already charts these indicators from the World Bank API; they are not yet in the warehouse or on Report Server.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/status-dark.svg">
  <img src="assets/status-light.svg" width="100%" alt="Built and pending work">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/plan-dark.svg">
  <img src="assets/plan-light.svg" width="100%" alt="Six implementation steps, not started">
</picture>

## Target model

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/target-model-dark.svg">
  <img src="assets/target-model-light.svg" width="100%" alt="Existing and planned warehouse tables">
</picture>

## Indicators
| Fact table | Indicator codes |
|---|---|
| `dw.fact_trade` | `NE.EXP.GNFS.ZS`, `NE.IMP.GNFS.ZS` |
| `dw.fact_health` | `SP.DYN.LE00.IN`, `SH.XPD.CHEX.GD.ZS` |
| `dw.fact_digital` | `IT.NET.USER.ZS`, `EG.ELC.ACCS.ZS` |

## Steps
- [ ] Add the six codes to `src/load_worldbank.py` and reload the source database.
- [ ] Create `dw.dim_year` and the three fact tables. Start from `extension/schema_concept.sql`, but key facts by country (`iso3`) instead of region and drop `is_simulated`.
- [ ] Extend `ssis/PackageBuilder.cs` with one data flow per fact table.
- [ ] Validate row counts against the source, as in `sql/03_validate.sql`.
- [ ] Add Trade, Health and Access pages to the Power BI dashboard, matching pages 14-16 of the business report.
- [ ] Upload to Report Server and capture screenshots.

Regional averages in the report are World Bank aggregates. Country-level facts averaged simply will not match them; weight by population or GDP.
