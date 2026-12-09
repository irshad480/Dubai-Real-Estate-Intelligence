-- PostgreSQL, run with psql from repository root after extracting source CSV to data/raw/.
-- Use a new, empty project database. This script never drops existing tables.
\set ON_ERROR_STOP on
BEGIN;
CREATE SCHEMA drei;
CREATE TABLE drei.sales_raw (
 transaction_id text PRIMARY KEY, instance_date date NOT NULL,
 reg_type_label text NOT NULL, area_id integer, area_name_en text,
 project_name text, master_project_name text, building_name text,
 property_type_label text NOT NULL, property_sub_type text, usage_label text NOT NULL,
 rooms_bucket integer, has_parking boolean, area_sqm numeric,
 price_aed bigint NOT NULL CHECK (price_aed>0), price_psf numeric,
 procedure_id integer NOT NULL, procedure_name_en text NOT NULL,
 is_pre_registration boolean NOT NULL, quality_flags integer NOT NULL,
 CHECK (area_sqm IS NULL OR area_sqm>0)
);
\copy drei.sales_raw FROM 'data/raw/dld_sales_transactions.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')
CREATE VIEW drei.sales AS SELECT transaction_id, instance_date, reg_type_label,
 COALESCE(area_id,0) AS area_id, COALESCE(area_name_en,'Unknown') AS area_name_en,
 project_name,master_project_name,building_name,property_type_label,property_sub_type,
 usage_label,rooms_bucket,has_parking,area_sqm,price_aed,price_psf,procedure_id,procedure_name_en,
 is_pre_registration,quality_flags,
 COALESCE(quality_flags=0 AND property_type_label IN ('Unit','Villa') AND usage_label='Residential' AND price_psf>0,false) AS price_eligible
 FROM drei.sales_raw;
CREATE INDEX sales_date_idx ON drei.sales_raw(instance_date);
CREATE INDEX sales_area_date_idx ON drei.sales_raw(area_id,instance_date);
CREATE INDEX sales_class_date_idx ON drei.sales_raw(property_type_label,instance_date);
COMMIT;
ANALYZE drei.sales_raw;
