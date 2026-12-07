# Runbook: reperform from step 1

Steps marked **(prior)** were already in place before the recorded session. They are written from the resulting configuration and have not been re-run.

## Part A. AWS

**1. Launch the SQL server (prior).** EC2 > Launch instance: name `worldbank-lab-sql-01`, Windows Server base AMI, 100 GiB gp3, key pair (download and keep the `.pem`), default VPC, IAM role with `AmazonSSMManagedInstanceCore`, RDP allowed only from your own IP. Associate an Elastic IP.

**2. Launch the SSIS server (prior)** in the same VPC and subnet. Note its security group and private IP.

**3. Install SQL Server (prior)** with Database Engine, default instance, and your Windows administrator as sysadmin.

**4. Change the instance type.** Stop the instance, then Actions > Instance settings > Change instance type > `m7i-flex.large`. On the free plan only eligible types are offered.

**5. Enable termination protection.** Actions > Instance settings > Change termination protection > Enable.

**6. Check storage.** Storage tab: gp3, at least 60 GiB.

**7. Create the SQL security group.** EC2 > Security Groups > Create: name `worldbank-lab-sql-sg`, same VPC, inbound Custom TCP 1433, source = the SSIS server's security group.

**8. Attach it.** SQL instance > Actions > Security > Change security groups > add it and keep the existing group.

**9. Check the IAM role** includes `AmazonSSMManagedInstanceCore`.

**10. Start the instance** and confirm it is Online in Systems Manager > Fleet Manager.

## Part B. Access

**11. Reset the Windows password if the key file is lost.** Systems Manager > Session Manager > connect, then run `net user Administrator *` and type the new password.

**12. Open the desktop.** Fleet Manager > node > Remote desktop, sign in as `Administrator`. The Session Manager shell runs as `ssm-user`, which has no SQL login.

## Part C. SQL Server (PowerShell as Administrator)

Copy `sql/`, `scripts/` and `src/` to `C:\worldbank`, then `cd C:\worldbank`.

**13. Create databases and tables.**
```powershell
sqlcmd -S localhost -E -C -b -W -i sql\01_schema.sql
```
Expect five tables.

**14. Enable SQL logins and open the firewall** to the SSIS server only.
```powershell
powershell -ExecutionPolicy Bypass -File scripts\configure_network.ps1 -SsisPrivateIp <SSIS private IP>
```

**15. Create the ETL login.** Type a strong password with no single quote; share it outside this repository.
```powershell
powershell -ExecutionPolicy Bypass -File scripts\create_etl_login.ps1
```

## Part D. Data

**16. Install Python.**
```powershell
powershell -ExecutionPolicy Bypass -File scripts\install_python.ps1
```

**17. Load the data.**
```powershell
& 'C:\Program Files\Python313\python.exe' src\load_worldbank.py
```

**18. Validate.**
```powershell
sqlcmd -S localhost -E -C -W -i sql\03_validate.sql
```
Compare with the results in the README. World Bank revises data, so later counts can differ. Run step 17 again: counts must not double.

## Part E. Handover (not yet performed)

**19.** Start the SSIS server and test: `Test-NetConnection <SQL private IP> -Port 1433`, then sign in as `etl_user`.

**20.** SSIS owner builds the package (Conditional Split, Lookup, Derived Column), deploys to SSISDB and runs it.

**21. Stop both instances** when finished. Stopped instances still incur storage and Elastic IP charges.
