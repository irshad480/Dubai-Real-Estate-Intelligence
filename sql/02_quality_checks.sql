-- Expect 1,394,567 rows, distinct IDs equal rows, 28,994 flagged rows, 244 known areas.
SELECT COUNT(*) AS rows,COUNT(DISTINCT transaction_id) AS unique_ids,
 MIN(instance_date) AS first_date,MAX(instance_date) AS last_date,
 COUNT(*) FILTER (WHERE quality_flags<>0) AS flagged,
 COUNT(DISTINCT area_id) FILTER (WHERE area_id<>0) AS known_areas,
 COUNT(*) FILTER (WHERE price_eligible) AS eligible_rows,
 COUNT(*) FILTER (WHERE area_id=0) AS unknown_area_rows
FROM drei.sales;
SELECT quality_flags,COUNT(*) FROM drei.sales GROUP BY 1 ORDER BY 1;
-- Expect no rows: inconsistent area names or off-plan/pre-registration classifications.
SELECT area_id,COUNT(DISTINCT area_name_en) FROM drei.sales GROUP BY 1 HAVING COUNT(DISTINCT area_name_en)>1;
SELECT transaction_id FROM drei.sales WHERE (reg_type_label='Off-Plan') IS DISTINCT FROM is_pre_registration;
SELECT procedure_name_en,COUNT(*) AS records FROM drei.sales GROUP BY 1 ORDER BY 2 DESC;
