-- CONCEPT ONLY: not run on any server. Extends WorldBankDW with more dimensions and facts.
-- The simulated CSVs in extension/data are at region and year grain.
USE WorldBankDW;
GO
CREATE TABLE dw.dim_region (region_key INT IDENTITY PRIMARY KEY, region NVARCHAR(60) NOT NULL UNIQUE);
CREATE TABLE dw.dim_year (data_year SMALLINT PRIMARY KEY, decade SMALLINT NOT NULL, is_covid_period BIT NOT NULL);
CREATE TABLE dw.fact_trade (
    region_key INT NOT NULL REFERENCES dw.dim_region, data_year SMALLINT NOT NULL REFERENCES dw.dim_year,
    exports_pct_gdp DECIMAL(6,2), imports_pct_gdp DECIMAL(6,2), is_simulated BIT NOT NULL,
    PRIMARY KEY (region_key, data_year));
CREATE TABLE dw.fact_health (
    region_key INT NOT NULL REFERENCES dw.dim_region, data_year SMALLINT NOT NULL REFERENCES dw.dim_year,
    life_expectancy_years DECIMAL(5,2), health_spend_pct_gdp DECIMAL(5,2), is_simulated BIT NOT NULL,
    PRIMARY KEY (region_key, data_year));
CREATE TABLE dw.fact_digital (
    region_key INT NOT NULL REFERENCES dw.dim_region, data_year SMALLINT NOT NULL REFERENCES dw.dim_year,
    internet_users_pct DECIMAL(5,2), electricity_access_pct DECIMAL(5,2), is_simulated BIT NOT NULL,
    PRIMARY KEY (region_key, data_year));
