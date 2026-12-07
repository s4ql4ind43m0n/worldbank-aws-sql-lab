# What happened (session of 8 December 2026, Pakistan time)

## Changes made
1. SQL instance type `c7i-flex.large` to `m7i-flex.large`.
2. Termination protection enabled.
3. Security group `worldbank-lab-sql-sg` created and attached.
4. SQL instance started.
5. Administrator password reset through Session Manager.
6. `WorldBank` and `WorldBankDW` created with five tables.
7. SQL authentication changed from Windows-only to mixed; SQL Server restarted.
8. Windows Firewall rule for 1433 added.
9. Python 3.13.17, `requests` and `pyodbc` installed.
10. World Bank data loaded, then reloaded to confirm no duplicates.
11. `etl_user` created and its permissions checked by impersonation.
12. `etl_user` password reset after sign-in from the SSIS server failed.
13. On the SSIS server: CLR enabled, `SSISDB` catalog created.
14. ETL package built, deployed and run twice successfully.

The scripts here are tidied versions of the commands typed during the session. The wrappers in `scripts/` and `sql/03_validate.sql` have not been run as files. The library-loading fixes in `ssis/Run-Etl.ps1` were applied by hand during the session; the tidied file has not been run from a clean server.

## Problems and workarounds
| Problem | What was done |
|---|---|
| Local AWS CLI keys invalid or expired | Used the signed-in console |
| CloudShell unavailable (account verification in progress) | Used the console |
| `m7i-flex.xlarge` not offered on the free plan | Used `m7i-flex.large` |
| Key file for `sql-server-key` not found | Reset the password through Session Manager |
| `ssm-user` could not log in to SQL Server | Used remote desktop as Administrator |
| Typing did not reach the console password prompt | Used a `Get-Credential` pop-up box |
| Remote desktop typing scrambled a line in copied files | Compared checksums and repaired the line |
| Catalog library could not load its dependencies | Resolved them from the SSMS and Integration Services folders |
| 32-bit runtime library picked by a 64-bit shell | Excluded `GAC_32` |

## Differences from the plan
- SQL Server 2025 and Windows Server 2025, where the plan named 2022.
- 8 GB of memory instead of the planned 16 GB.

## Open items
- Consider removing the port 80 rule if nothing uses it.
- Consider a narrower IAM role than the broad default one.
- Consider encrypted volumes and a backup or snapshot.
