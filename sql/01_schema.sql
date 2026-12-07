-- Source and warehouse databases. Safe to rerun; deletes nothing.
-- sqlcmd -S localhost -E -C -b -i sql\01_schema.sql
IF DB_ID('WorldBank') IS NULL CREATE DATABASE WorldBank;
IF DB_ID('WorldBankDW') IS NULL CREATE DATABASE WorldBankDW;
GO
USE WorldBank;
GO
IF SCHEMA_ID('wb') IS NULL EXEC('CREATE SCHEMA wb');
GO
IF OBJECT_ID('wb.country') IS NULL CREATE TABLE wb.country (
    iso3 CHAR(3) NOT NULL PRIMARY KEY,
    iso2 CHAR(2) NOT NULL,
    country_name NVARCHAR(100) NOT NULL,
    region NVARCHAR(60) NOT NULL,
    income_level NVARCHAR(40) NOT NULL,
    capital_city NVARCHAR(80) NULL);
IF OBJECT_ID('wb.indicator') IS NULL CREATE TABLE wb.indicator (
    indicator_code VARCHAR(30) NOT NULL PRIMARY KEY,
    indicator_name NVARCHAR(120) NOT NULL);
IF OBJECT_ID('wb.indicator_value') IS NULL CREATE TABLE wb.indicator_value (
    iso3 CHAR(3) NOT NULL REFERENCES wb.country(iso3),
    indicator_code VARCHAR(30) NOT NULL REFERENCES wb.indicator(indicator_code),
    data_year SMALLINT NOT NULL,
    value FLOAT NOT NULL,
    CONSTRAINT PK_indicator_value PRIMARY KEY (iso3, indicator_code, data_year));
GO
USE WorldBankDW;
GO
IF SCHEMA_ID('dw') IS NULL EXEC('CREATE SCHEMA dw');
GO
IF OBJECT_ID('dw.dim_country') IS NULL CREATE TABLE dw.dim_country (
    iso3 CHAR(3) NOT NULL PRIMARY KEY,
    country_name NVARCHAR(100) NOT NULL,
    region NVARCHAR(60) NOT NULL,
    income_level NVARCHAR(40) NOT NULL);
IF OBJECT_ID('dw.fact_indicator') IS NULL CREATE TABLE dw.fact_indicator (
    iso3 CHAR(3) NOT NULL,
    indicator_name NVARCHAR(120) NOT NULL,
    data_year SMALLINT NOT NULL,
    value FLOAT NOT NULL,
    value_scaled FLOAT NOT NULL,
    unit NVARCHAR(20) NOT NULL,
    load_date DATETIME NOT NULL,
    CONSTRAINT PK_fact_indicator PRIMARY KEY (iso3, indicator_name, data_year),
    CONSTRAINT FK_fact_country FOREIGN KEY (iso3) REFERENCES dw.dim_country(iso3));
GO
SELECT 'wb' db, name FROM WorldBank.sys.tables UNION ALL SELECT 'dw', name FROM WorldBankDW.sys.tables;
