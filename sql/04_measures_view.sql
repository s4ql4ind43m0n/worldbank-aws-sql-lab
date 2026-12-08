-- Calculated measures used by the case-study reports.
CREATE OR ALTER VIEW dw.v_country_year AS
WITH p AS (
  SELECT iso3, data_year,
    MAX(CASE WHEN unit='US$ bn' THEN value_scaled END) AS gdp_bn,
    MAX(CASE WHEN unit='million people' THEN value_scaled END) AS pop_m
  FROM dw.fact_indicator GROUP BY iso3, data_year)
SELECT c.country_name, c.region, c.income_level, p.iso3, p.data_year, p.gdp_bn, p.pop_m,
  p.gdp_bn * 1000 / NULLIF(p.pop_m, 0) AS gdp_per_capita,
  100 * (p.gdp_bn / NULLIF(LAG(p.gdp_bn) OVER (PARTITION BY p.iso3 ORDER BY p.data_year), 0) - 1) AS gdp_growth_pct,
  100 * (p.pop_m / NULLIF(LAG(p.pop_m) OVER (PARTITION BY p.iso3 ORDER BY p.data_year), 0) - 1) AS pop_growth_pct,
  RANK() OVER (PARTITION BY p.data_year ORDER BY p.gdp_bn DESC) AS gdp_rank
FROM p JOIN dw.dim_country c ON c.iso3 = p.iso3;
