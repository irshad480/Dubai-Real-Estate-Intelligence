-- Annual activity and YoY (exclude partial 2026 and sparse earliest history from trend).
WITH annual AS (
 SELECT EXTRACT(YEAR FROM instance_date)::int AS year,COUNT(*) AS transactions,
 SUM(price_aed) AS registered_value,
 PERCENTILE_CONT(.5) WITHIN GROUP(ORDER BY price_psf) FILTER(WHERE price_eligible) AS median_residential_psf,
 COUNT(*) FILTER(WHERE price_eligible) AS eligible_rows,
 AVG((reg_type_label='Off-Plan')::int) AS off_plan_share
 FROM drei.sales WHERE instance_date>='2014-01-01' AND instance_date<'2026-01-01' GROUP BY 1
), growth AS (
 SELECT *, transactions::numeric/NULLIF(LAG(transactions) OVER(ORDER BY year),0)-1 AS volume_yoy,
 registered_value/NULLIF(LAG(registered_value) OVER(ORDER BY year),0)-1 AS value_yoy
 FROM annual
) SELECT * FROM growth WHERE year>=2015 ORDER BY year;
-- Matched cutoff comparisons (snapshot through December 7, 2026).
WITH ytd AS (
 SELECT EXTRACT(YEAR FROM instance_date)::int AS year,COUNT(*) AS transactions,SUM(price_aed) AS value_aed
 FROM drei.sales WHERE instance_date BETWEEN '2025-01-01' AND '2025-12-07'
 OR instance_date BETWEEN '2026-01-01' AND '2026-12-07' GROUP BY 1
) SELECT *,transactions::numeric/NULLIF(LAG(transactions) OVER(ORDER BY year),0)-1 AS volume_change,
 value_aed/NULLIF(LAG(value_aed) OVER(ORDER BY year),0)-1 AS value_change FROM ytd ORDER BY year;
-- Registration mix and price benchmark by property type.
SELECT property_type_label,reg_type_label,COUNT(*) AS transactions,SUM(price_aed) AS registered_value,
 PERCENTILE_CONT(.5) WITHIN GROUP(ORDER BY price_aed) AS median_price,
 PERCENTILE_CONT(.5) WITHIN GROUP(ORDER BY price_psf) FILTER(WHERE price_eligible) AS median_residential_psf,
 COUNT(*) FILTER(WHERE price_eligible) AS eligible_rows
FROM drei.sales WHERE instance_date>='2025-01-01' AND instance_date<'2026-01-01' GROUP BY 1,2 ORDER BY 3 DESC;
