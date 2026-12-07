-- Least-privilege ETL login. The password comes from $env:EtlPassword (no single quotes).
-- Run it through scripts\create_etl_login.ps1 so the password is never saved.
IF SUSER_ID('etl_user') IS NULL CREATE LOGIN etl_user WITH PASSWORD = N'$(EtlPassword)', CHECK_POLICY = ON;
GO
USE WorldBank;
GO
IF USER_ID('etl_user') IS NULL CREATE USER etl_user FOR LOGIN etl_user;
GRANT SELECT ON SCHEMA::wb TO etl_user;
GO
USE WorldBankDW;
GO
IF USER_ID('etl_user') IS NULL CREATE USER etl_user FOR LOGIN etl_user;
GRANT SELECT, INSERT, DELETE ON SCHEMA::dw TO etl_user;
GO
SELECT name, type_desc, is_disabled FROM sys.server_principals WHERE name = 'etl_user';
