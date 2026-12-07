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

No Analysis Services model and no Power BI dashboard have been built. To start a dashboard: Power BI Desktop > SQL Server > server `localhost`, database `WorldBankDW`.
