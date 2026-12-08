# Reporting

Everything below is published to Power BI Report Server on the SQL server and reads `WorldBankDW`. Open the portal on the SQL server at `http://localhost/Reports`.

| Item | Type | Location in the portal |
|---|---|---|
| WorldBank Dashboard | Power BI report, 2 pages | Home |
| WorldBank Indicators | Paginated report | Home |
| Five case studies | Paginated reports | Home > Case Studies |

![Portal home](evidence/portal-home.png)

## Calculated measures

### In the warehouse
[`sql/04_measures_view.sql`](../sql/04_measures_view.sql) creates `dw.v_country_year`, one row per country and year:

| Column | Meaning |
|---|---|
| `gdp_bn`, `pop_m` | GDP in US$ billion, population in millions |
| `gdp_per_capita` | GDP divided by population, in US$ |
| `gdp_growth_pct` | Change in GDP from the previous year |
| `pop_growth_pct` | Change in population from the previous year |
| `gdp_rank` | Position by GDP within the year |

GDP is in current US dollars, so `gdp_growth_pct` includes inflation and exchange-rate movement. It is not real growth.

### In Power BI (DAX)
```dax
Total GDP US$ bn = SUM(Query1[GDP US$ bn])
Total Population m = SUM(Query1[Population million])
GDP per Person US$ =
    DIVIDE([Total GDP US$ bn] * 1000,
           CALCULATE([Total Population m], FILTER(Query1, NOT ISBLANK(Query1[GDP US$ bn]))))
Countries Reporting = DISTINCTCOUNT(Query1[Country])
```
GDP per person counts population only for rows that have a GDP value. The totals add across years, so use them with one year selected.

## Case studies
Each report has a Year picker (default 2024), a column chart and a table. The figures below are for 2024 unless stated, in current US dollars.

| Report | Question | What the data shows |
|---|---|---|
| 01 Top 10 Economies | Which economies are largest, and how fast are they growing? | United States first at US$29.3 trillion, China second at US$18.7 trillion |
| 02 Regional Comparison | How is world output shared between regions? | North America 28.5% and East Asia & Pacific 28.4%, almost level |
| 03 Pakistan and Neighbours | How does income per person in Pakistan compare? | Pakistan US$1,479; China US$13,293; India US$2,592; Bangladesh US$2,593; only Afghanistan is lower (US$417) |
| 04 COVID-19 Shock | How hard did 2020 hit the 15 largest economies of 2019? | 14 shrank (Brazil most, -21.2%), China grew 3.0%; by 2021 only Brazil and Japan were still below 2019 |
| 05 Income per Person Leaders | Which countries with at least 1 million people lead? | Ireland US$112,895, Switzerland US$107,702, Singapore US$94,897 |

Report 04 compares 2019, 2020 and 2021 and ignores the Year picker.

![Case Studies folder](evidence/case-studies-folder.png)
![Pakistan and neighbours](evidence/case-study-pakistan.png)

Publishing script: [`report/Publish-CaseStudies.ps1`](../report/Publish-CaseStudies.ps1). Its commands were run interactively; the file itself has not been run. Publishing twice under the same name will fail.

## Power BI dashboard
The file is `C:\worldbank\WorldBankDashboard.pbix` on the SQL server (not in this repository).

- **Page 1:** GDP by year, population by year, country slicer. With no country selected the charts show totals across all countries. GDP totals can understate years where some countries have no value.
- **Page 2:** cards for the four DAX measures, GDP by region, year slicer (saved on 2024: US$110.62 trillion, 8.12 billion people, US$13.83 thousand per person, 217 countries).
- Source: `localhost`, database `WorldBankDW`, Import mode, Windows authentication. The connection is unencrypted, accepted only because client and server are the same machine.
- The data is imported into the file. No scheduled refresh is set up, so after a new load, refresh in Power BI Desktop and upload again.

Source query:
```sql
SELECT c.country_name AS Country, c.region AS Region, CAST(f.data_year AS varchar(4)) AS [Year],
       MAX(CASE WHEN f.unit='US$ bn' THEN f.value_scaled END) AS [GDP US$ bn],
       MAX(CASE WHEN f.unit='million people' THEN f.value_scaled END) AS [Population million]
FROM dw.fact_indicator f JOIN dw.dim_country c ON c.iso3=f.iso3
GROUP BY c.country_name, c.region, f.data_year
```

Upload to the portal (PowerShell on the SQL server):
```powershell
$b = @{ '@odata.type'='#Model.PowerBIReport'; Name='WorldBank Dashboard'; Path='/'
        Content=[Convert]::ToBase64String([IO.File]::ReadAllBytes('C:\worldbank\WorldBankDashboard.pbix')) } | ConvertTo-Json
Invoke-RestMethod http://localhost/Reports/api/v2.0/CatalogItems -Method Post -Body $b -ContentType 'application/json' -UseDefaultCredentials
```

![Dashboard page 2 in the portal](evidence/powerbi-measures-page.png)
![Dashboard page 1 filtered to one country](evidence/powerbi-dashboard.png)

## WorldBank Indicators report
- `http://localhost/Reports/report/WorldBank%20Indicators`
- Country picker (default Pakistan), GDP column chart, yearly table of GDP (US$ bn) and population (million).
- It connects with the viewer's Windows account.
- Build and publish: [`report/Publish-Report.ps1`](../report/Publish-Report.ps1). Its commands were run interactively; the file itself has not been run.

![Report in the portal](evidence/web-report.png)

## Installed BI tools
| Tool | SQL server | SSIS server |
|---|---|---|
| Database Engine, SSIS, SSAS, SSRS, SSMS 22 | Yes | Yes |
| Power BI Report Server, Report Builder | Yes | No |
| Power BI Desktop (Report Server edition, September 2026) | Yes | No |
| Visual Studio with BI projects | No | No |

No Analysis Services model has been built.
