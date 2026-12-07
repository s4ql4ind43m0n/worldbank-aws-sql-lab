SELECT 'country' t, COUNT(*) row_count FROM WorldBank.wb.country
UNION ALL SELECT 'indicator', COUNT(*) FROM WorldBank.wb.indicator
UNION ALL SELECT 'indicator_value', COUNT(*) FROM WorldBank.wb.indicator_value;
SELECT indicator_code, MIN(data_year) first_year, MAX(data_year) last_year, COUNT(*) row_count
FROM WorldBank.wb.indicator_value GROUP BY indicator_code;
SELECT SERVERPROPERTY('IsIntegratedSecurityOnly') AS windows_only;  -- expect 0
