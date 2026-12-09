-- Area volume ranking, share, and concentration; exclude unknown area from ranking only.
WITH a AS (
 SELECT area_id,area_name_en,COUNT(*) AS transactions,SUM(price_aed) AS value_aed,
 COUNT(*) FILTER(WHERE price_eligible) AS eligible_rows,
 PERCENTILE_CONT(.5) WITHIN GROUP(ORDER BY price_psf) FILTER(WHERE price_eligible) AS median_psf
 FROM drei.sales WHERE instance_date>='2025-01-01' AND instance_date<'2026-01-01' GROUP BY 1,2
), ranked AS (
 SELECT *,DENSE_RANK() OVER(ORDER BY transactions DESC) AS volume_rank,
 transactions::numeric/SUM(transactions) OVER() AS known_area_volume_share
 FROM a WHERE area_id<>0
) SELECT *,CASE WHEN eligible_rows>=100 THEN median_psf END AS benchmark_psf FROM ranked ORDER BY volume_rank;
-- Compare eligible pricing cohort, not repeat-sale appreciation. Require >=100 records in each year.
WITH area_year AS (
 SELECT area_id,area_name_en,EXTRACT(YEAR FROM instance_date)::int AS year,COUNT(*) AS n,
 PERCENTILE_CONT(.5) WITHIN GROUP(ORDER BY price_psf) AS median_psf
 FROM drei.sales WHERE price_eligible AND instance_date>='2024-01-01' AND instance_date<'2026-01-01'
 GROUP BY 1,2,3
) SELECT b.area_name_en,a.n AS n_2024,b.n AS n_2025,a.median_psf AS psf_2024,b.median_psf AS psf_2025,
 b.median_psf/NULLIF(a.median_psf,0)-1 AS median_psf_change,b.n::numeric/NULLIF(a.n,0)-1 AS eligible_volume_change
 FROM area_year a JOIN area_year b ON a.area_id=b.area_id AND a.year=2024 AND b.year=2025
 WHERE a.n>=100 AND b.n>=100 ORDER BY median_psf_change DESC;
-- Price bands in the eligible residential cohort (2025).
SELECT CASE WHEN price_aed<500000 THEN '<500K' WHEN price_aed<1000000 THEN '500K–1M'
 WHEN price_aed<2000000 THEN '1M–2M' WHEN price_aed<5000000 THEN '2M–5M' ELSE '5M+' END AS price_band,
 COUNT(*) AS transactions, PERCENTILE_CONT(.5) WITHIN GROUP(ORDER BY price_psf) AS median_psf
 FROM drei.sales WHERE price_eligible AND instance_date>='2025-01-01' AND instance_date<'2026-01-01' GROUP BY 1 ORDER BY 2 DESC;
