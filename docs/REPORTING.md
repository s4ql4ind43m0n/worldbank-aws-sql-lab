# Reporting

A paginated report on `WorldBankDW`, published to Power BI Report Server on the SQL server.

- Open on the SQL server: `http://localhost/Reports/report/WorldBank%20Indicators`
- Country picker (default Pakistan), GDP column chart, yearly table of GDP (US$ bn) and population (million).
- It connects with the viewer's Windows account.
- Build and publish: [`report/Publish-Report.ps1`](../report/Publish-Report.ps1). During the session its commands were run interactively; the file itself has not been run. Publishing twice under the same name will fail.

![Report in the portal](evidence/web-report.png)

## Installed BI tools
| Tool | SQL server | SSIS server |
|---|---|---|
| Database Engine, SSIS, SSAS, SSRS, SSMS 22 | Yes | Yes |
| Power BI Report Server, Report Builder | Yes | No |
| Power BI Desktop (Report Server edition, September 2026) | Installed, opens | No |
| Visual Studio with BI projects | No | No |

No Analysis Services model has been built.

## Power BI dashboard
Saved on the SQL server as `C:\worldbank\WorldBankDashboard.pbix` (not in this repository, not published to Report Server).

- Source: `localhost`, database `WorldBankDW`, Import mode, Windows authentication. The connection is unencrypted, accepted only because client and server are the same machine.
- Visuals: GDP (US$ bn) by year, population (million) by year, country slicer. With no country selected the charts show totals across all countries. GDP totals can understate years where some countries have no value.

Source query:
```sql
SELECT c.country_name AS Country, c.region AS Region, CAST(f.data_year AS varchar(4)) AS [Year],
       MAX(CASE WHEN f.unit='US$ bn' THEN f.value_scaled END) AS [GDP US$ bn],
       MAX(CASE WHEN f.unit='million people' THEN f.value_scaled END) AS [Population million]
FROM dw.fact_indicator f JOIN dw.dim_country c ON c.iso3=f.iso3
GROUP BY c.country_name, c.region, f.data_year
```

![Dashboard filtered to one country](evidence/powerbi-dashboard.png)
