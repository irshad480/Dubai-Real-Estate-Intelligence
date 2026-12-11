# Dubai Real Estate Intelligence

![Dubai Real Estate Intelligence](Assets/dubai-real-estate-banner.png)

> Part of my data analytics portfolio: [irshad480.github.io](https://irshad480.github.io/)  
> Repository: [Dubai Real Estate Intelligence](https://github.com/irshad480/Dubai-Real-Estate-Intelligence)

**Python · Pandas · PostgreSQL · SQL · Power Query · DAX · Power BI**

---

## 📌 Project Overview

An end-to-end real estate analytics project examining **1.39 million registered property transaction records** across Dubai. The project combines data preparation, validation, SQL analysis and interactive business intelligence to explore market activity, geographical concentration, property composition, residential pricing and registration dynamics.

The seven-page Power BI report is designed to support market research, commercial analysis and evidence-based decision-making in the UAE real estate sector.

---

## 🎯 Business Problem

Real estate market analysts need to understand where transaction activity is concentrated, how registered prices vary across property segments, and how market composition changes over time. Transaction counts and registered values alone do not explain these patterns; reliable comparisons also require consistent time periods, appropriate pricing cohorts and sufficient sample sizes.

### Project Objectives

- Track registered transaction volume, value and median prices over time.
- Identify leading areas by transaction activity and benchmark residential pricing.
- Examine property classes, usage categories, room counts and property sizes.
- Compare ready and off-plan registrations by activity, value and residential price per square foot (PSF).
- Evaluate full-year growth and matched year-to-date (YTD) performance.
- Highlight areas for further investigation using comparable residential pricing cohorts.

---

## 📊 Dataset

| Attribute | Details |
|---|---|
| Source | [Dubai Real Estate Sales Transactions — Hugging Face](https://huggingface.co/datasets/dubairealestatedata/dubai-real-estate-sales-transactions) (publisher's DLD-derived dataset) |
| Snapshot date | 7 December 2026 |
| Registered transaction records | 1,394,567 |
| Original source columns | 20 |
| Known registered areas | 244 |
| Duplicate transaction IDs | 0 (reported source audit) |
| Eligible residential price records | 1,102,772 |
| Data grain | One registered transaction record per transaction ID |
| Source date range | 1 January 1975 – 7 December 2026 |
| Full-year trend window | 2015–2025 |

The earliest historical observations are sparse. The report focuses its annual trend visuals on 2015–2025 and compares 2026 YTD with the same calendar period in 2025.

The raw CSV is not bundled in this repository. Obtain it separately from the dataset publisher. The original data and associated licensing remain subject to the source terms.

---

## 🔍 Data Preparation & Validation

Python and Pandas were used to prepare the transaction data and implement reproducible data-quality checks:

- Source schema and date-format validation.
- Unique, non-null transaction ID checks.
- Positive registered price and property area checks.
- Missing-value profiling and unknown-area handling.
- Area ID/name and registration-status consistency checks.
- Source quality-flag analysis.
- Residential pricing eligibility classification and date feature engineering.
- Annual summaries and area-level pricing comparisons.
- Independent SQLite reconciliation of annual transaction counts, registered values and eligible record counts against Pandas.

Residential PSF metrics use source-unflagged residential Unit/Villa records with positive `price_psf`. Area pricing benchmarks require at least 100 eligible records; comparative annual area cohorts require at least 100 eligible records in each year.

**PostgreSQL** scripts provide a separate analytical workflow using a typed source table, analytical view, indexes, CTEs, window functions, ranking, conditional aggregation and `PERCENTILE_CONT` median calculations.

---

## 🛠️ Tools & Technologies

| Tool | Application |
|---|---|
| Python / Pandas | Data preparation, validation and aggregation |
| SQLite | Independent reconciliation of annual aggregates |
| PostgreSQL / SQL | Schema design, quality checks and analytical queries |
| Power Query | Data import and transformation |
| DAX | KPI measures, medians, filter-context calculations and time comparisons |
| Power BI Desktop | Data modeling, interactive reporting and navigation |
| Power BI map visual | Geographical visualization of seven selected area reference points |
| GitHub | Versioned project files and documentation |

### Analytical Workflow

```mermaid
flowchart LR
    A[DLD-derived CSV] --> B[Python / Pandas validation]
    B --> C[Audit and aggregate outputs]
    A --> D[PostgreSQL analytical layer]
    A --> E[Power Query]
    E --> F[Power BI semantic model]
    F --> G[DAX measures]
    G --> H[Interactive report]
```

Power BI imports the source data through Power Query. PostgreSQL is a separate analytical layer and is not a required live connection for viewing the saved report.

---

## 📈 Key Performance Indicators

| KPI | All records in report snapshot | Full calendar year 2025 |
|---|---:|---:|
| Registered transactions | 1,394,567 | 214,802 |
| Registered value | AED 3.85T | AED 682.27B |
| Median registered price | AED 1.36M | AED 1.55M |
| Median eligible residential PSF | AED 1,311 | AED 1,686.15 |
| Off-plan transaction share | 46.8% | 62.56% |
| Eligible residential price records | 1,102,772 | 178,961 |

All-record values are rounded as displayed in the final report. The 2025 figures are from the project's documented source analysis; they are not independently verified official market totals.

---

## 📊 Power BI Dashboard

The report contains **seven pages** with a consistent navy-and-gold design, sidebar navigation, reset-filter controls and interactive year, property-class and registration slicers on the exploratory pages. Strategic Insights uses a fixed comparison period.

### 00 — Home

Central navigation hub with report sections, data source and methodology notes.

![Home](Assets/dubai-home.png)

### 01 — Executive Overview

Market-level KPIs, annual registered value trend, registration mix, leading transaction areas and registered value by property class.

![Executive Overview](Assets/dubai-executive-overview.png)

### 02 — Location Intelligence

Area-level comparisons, transaction hotspots for seven mapped areas, residential PSF rankings with minimum sample-size requirements and registered value across leading transaction areas.

![Location Intelligence](Assets/dubai-location-intelligence.png)

### 03 — Property Intelligence

Property class distribution, median registered prices, usage mix, property size and room-level comparisons.

![Property Intelligence](Assets/dubai-property-intelligence.png)

### 04 — Pricing Intelligence

Residential PSF trends, ready versus off-plan benchmarks, median registered prices across leading transaction areas and residential price eligibility by property class.

![Pricing Intelligence](Assets/dubai-pricing-intelligence.png)

### 05 — Market Dynamics

Off-plan share over time, ready/off-plan registered value, registration procedures and usage-based transaction composition.

![Market Dynamics](Assets/dubai-market-dynamics.png)

### 06 — Strategic Insights

2025 full-year growth versus 2024, area-level residential pricing cohort comparisons and matched 2026 YTD performance through 7 December.

![Strategic Insights](Assets/dubai-strategic-insights.png)

---

## 💡 Key Findings

### Market growth

- In 2025, registered transaction volume increased **19.7%** and registered value increased **31.2%** compared with 2024.
- Median eligible residential PSF increased **8.4%** over the same full-year comparison.

### Geographical concentration

- Across the full snapshot, Marsa Dubai leads transaction activity with **105,999 records** and approximately **AED 288.06B** in registered value.
- Business Bay and Burj Khalifa show higher median eligible residential PSF than Al Thanyah Fifth and Al Warsan First in the displayed all-period comparison.

### Property and registration mix

- Residential usage accounts for approximately **86.0%** of registered transaction records.
- Units account for **77.14%** of the property-class transaction mix.
- Off-plan registrations account for **46.8%** of the full snapshot and **62.56%** of 2025 activity.
- The all-period median eligible residential PSF is AED 1,583 for off-plan and AED 961 for ready registrations. This is an observed comparison, not a like-for-like price premium or investment return.

### Matched YTD performance

- The 2026 snapshot shows a **25.5% decline in registered transaction volume** and a **28.0% decline in registered value** compared with 1 January–7 December 2025.
- These comparisons describe the supplied snapshot; incomplete coverage or reporting delays may affect the result. They are not forecasts or final full-year 2026 totals.

---

## 📋 Business Applications

- Prioritize market and area-level research using transaction activity, registered value and eligible price benchmarks.
- Investigate differences in property and registration mix before interpreting price movements.
- Monitor ready versus off-plan activity using consistent time periods.
- Use minimum sample-size thresholds when comparing residential pricing cohorts.
- Confirm source coverage and reporting completeness before making decisions based on YTD changes.

---

## 📂 Repository Structure

```text
Dubai-Real-Estate-Intelligence/
├── Assets/
│   ├── dubai-executive-overview.png
│   ├── dubai-home.png
│   ├── dubai-location-intelligence.png
│   ├── dubai-market-dynamics.png
│   ├── dubai-pricing-intelligence.png
│   ├── dubai-property-intelligence.png
│   ├── dubai-real-estate-banner.png
│   └── dubai-strategic-insights.png
├── powerbi/
│   └── DubaiRealEstate.pbix
├── python/
│   └── prepare.py
├── sql/
│   ├── 01_schema_and_load.sql
│   ├── 02_quality_checks.sql
│   ├── 03_market_analysis.sql
│   └── 04_location_and_pricing.sql
└── README.md
```

---

## 🚀 How to Run the Project

### 1. Power BI report

Download [DubaiRealEstate.pbix](powerbi/DubaiRealEstate.pbix) and open it using a compatible version of Power BI Desktop. The saved report can be explored without first setting up PostgreSQL. For refreshing, download the original dataset and update the `DataFile` parameter or source path in **Transform data** to match your local CSV location. The map visual requires map access to be enabled and an internet connection for the basemap.

### 2. Python data preparation

Use Python 3.11 or later. Download and extract the source CSV and create a local `data/raw/` folder under the repository root. Save the source as `data/raw/dld_sales_transactions.csv`.

```bash
python -m pip install pandas
python python/prepare.py data/raw/dld_sales_transactions.csv --output data/processed
```

To generate audit outputs and summaries without writing the large cleaned fact and dimension exports:

```bash
python python/prepare.py data/raw/dld_sales_transactions.csv --output data/processed --audit-only
```

The script creates the output directory and writes `quality.json`, `metrics.json`, annual summaries and area/segment comparisons. The `data/` directories and generated outputs are created locally and are not included in this repository.

### 3. PostgreSQL analysis (optional)

Install PostgreSQL, create a new empty project database, and run the SQL scripts in order from the repository root, after placing the CSV at the path above:

```bash
createdb dubai_real_estate
psql -d dubai_real_estate -f sql/01_schema_and_load.sql
psql -d dubai_real_estate -f sql/02_quality_checks.sql
psql -d dubai_real_estate -f sql/03_market_analysis.sql
psql -d dubai_real_estate -f sql/04_location_and_pricing.sql
```

The first script creates the `drei` schema, imports the data and creates the analytical view and indexes. It is intended for a new database. The PostgreSQL scripts are included for reproducibility; the independent annual reconciliation implemented in Python uses SQLite.

---

## ⚠️ Methodology & Limitations

- Registered transactions are records, not unique buyers, sellers or properties. Registered value represents source-reported consideration, not company revenue.
- Residential PSF calculations exclude ineligible property classes and source-flagged records. Blank residential PSF values for Building and Land represent non-applicability, not zero prices.
- Area-level median PSF changes are sensitive to the mix of properties registered; they do not establish individual property appreciation or investment returns.
- The map uses seven selected approximate area reference points, not precise property locations or community boundaries; the broader dataset covers 244 known areas.
- 2026 data is a partial-year snapshot through 7 December and may be incomplete. Matched YTD comparisons are not forecasts.
- This independent educational project uses publisher-provided DLD-derived records; it is not an official Dubai Land Department report.

---

## 👤 Author

**Muhammed Irshad** — Data Analytics Portfolio

- Portfolio: [irshad480.github.io](https://irshad480.github.io/)
- GitHub: [github.com/irshad480](https://github.com/irshad480)