"""Prepare and validate Dubai real estate transaction data."""

import argparse
import hashlib
import json
import sqlite3
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
SOURCE_COLS = [
    'transaction_id', 'instance_date', 'reg_type_label', 'area_id',
    'area_name_en', 'project_name', 'master_project_name', 'building_name',
    'property_type_label', 'property_sub_type', 'usage_label', 'rooms_bucket',
    'has_parking', 'area_sqm', 'price_aed', 'price_psf', 'procedure_id',
    'procedure_name_en', 'is_pre_registration', 'quality_flags',
]


def prepare(path):
    df = pd.read_csv(path, dtype={'transaction_id': 'string'}, low_memory=False)

    # Check the source before making any changes.
    if set(df.columns) != set(SOURCE_COLS):
        raise ValueError('Unexpected source schema')

    df['instance_date'] = pd.to_datetime(
        df['instance_date'], format='%Y-%m-%d', errors='raise'
    )
    if df['transaction_id'].isna().any() or not df['transaction_id'].is_unique:
        raise ValueError('Missing or duplicate transaction IDs')
    if df['price_aed'].isna().any() or not df['price_aed'].gt(0).all():
        raise ValueError('Missing or non-positive transaction prices')
    if not df['area_sqm'].dropna().gt(0).all():
        raise ValueError('Non-positive property area')
    if not df.groupby('area_id')['area_name_en'].nunique().le(1).all():
        raise ValueError('An area ID has multiple names')

    off_plan = df['reg_type_label'].eq('Off-Plan')
    if not off_plan.eq(df['is_pre_registration']).all():
        raise ValueError('Inconsistent registration status')

    missing_values = df.isna().sum().to_dict()

    df['area_id'] = df['area_id'].fillna(0).astype('int64')
    df['area_name_en'] = df['area_name_en'].fillna('Unknown')
    df['rooms_bucket'] = df['rooms_bucket'].astype('Int64')

    # Only unflagged residential units and villas qualify for PSF analysis.
    df['price_eligible'] = (
        df['quality_flags'].eq(0)
        & df['property_type_label'].isin(['Unit', 'Villa'])
        & df['usage_label'].eq('Residential')
        & df['price_psf'].gt(0)
    )

    df['year'] = df['instance_date'].dt.year
    df['month'] = df['instance_date'].dt.to_period('M').astype(str)
    return df, missing_values


def summarize(df):
    residential = df[df['price_eligible']]
    return {
        'transactions': len(df),
        'value_aed': int(df['price_aed'].sum()),
        'median_price_aed': float(df['price_aed'].median()),
        'eligible_psf_rows': len(residential),
        'median_residential_psf': float(residential['price_psf'].median()),
        'off_plan_share': float(df['reg_type_label'].eq('Off-Plan').mean()),
        'flagged_rows': int(df['quality_flags'].ne(0).sum()),
    }


def metrics(df):
    df_2024 = df[df['year'] == 2024]
    df_2025 = df[df['year'] == 2025]
    df_2026 = df[df['year'] == 2026]

    # The project's source snapshot ends on 7 December 2026.
    matched_dates = df['instance_date'].between('2025-01-01', '2025-12-07')
    df_ytd_2025 = df[matched_dates]

    sales_2024 = summarize(df_2024)
    sales_2025 = summarize(df_2025)
    sales_2026 = summarize(df_2026)
    ytd_2025 = summarize(df_ytd_2025)

    # Use unrounded sums and medians for growth calculations.

    return {
        'all': summarize(df),
        '2024': sales_2024,
        '2025': sales_2025,
        '2026_through_dec7': sales_2026,
        '2025_through_dec7': ytd_2025,
        '2025_count_growth': len(df_2025) / len(df_2024) - 1,
        '2025_value_growth': df_2025['price_aed'].sum() / df_2024['price_aed'].sum() - 1,
        '2025_psf_growth': (
            sales_2025['median_residential_psf']
            / sales_2024['median_residential_psf'] - 1
        ),
        '2026_matched_count_growth': len(df_2026) / len(df_ytd_2025) - 1,
        '2026_matched_value_growth': (
            df_2026['price_aed'].sum() / df_ytd_2025['price_aed'].sum() - 1
        ),
    }


def check_annual_totals(df):
    # Cross-check Pandas totals with an independent SQL calculation.
    with sqlite3.connect(':memory:') as conn:
        df[['year', 'price_aed', 'price_eligible']].to_sql(
            'sales', conn, index=False
        )
        query = '''
            SELECT year, COUNT(*), SUM(price_aed), SUM(price_eligible)
            FROM sales
            GROUP BY year
        '''
        for year, count, value, eligible in conn.execute(query):
            annual = df[df['year'] == year]
            expected = (
                len(annual),
                int(annual['price_aed'].sum()),
                int(annual['price_eligible'].sum()),
            )
            if (count, value, eligible) != expected:
                raise ValueError(f'Annual totals do not match for {year}')


def write_quality_report(df, missing_values, path, output):
    with open(path, 'rb') as source_file:
        source_hash = hashlib.file_digest(source_file, 'sha256').hexdigest()

    quality = {
        'rows': len(df),
        'columns_original': len(SOURCE_COLS),
        'first_date': str(df['instance_date'].min().date()),
        'last_date': str(df['instance_date'].max().date()),
        'duplicate_ids': int(df['transaction_id'].duplicated().sum()),
        'nulls_original': missing_values,
        'quality_flag_counts': {
            str(flag): int(count)
            for flag, count in df['quality_flags'].value_counts().items()
        },
        'distinct_known_areas': int(df.loc[df['area_id'] != 0, 'area_id'].nunique()),
        'reconciliation': (
            'SQLite annual row counts, value and eligible counts match Pandas exactly'
        ),
        'source_sha256': source_hash,
    }
    (output / 'quality.json').write_text(json.dumps(quality, indent=2))


def group_summary(df, column, include_missing=False):
    summary = df.groupby(column, dropna=not include_missing).agg(
        transactions=('transaction_id', 'size'),
        value_aed=('price_aed', 'sum'),
        median_price_aed=('price_aed', 'median'),
    )
    residential = df[df['price_eligible']]
    median_psf = residential.groupby(column, dropna=not include_missing)['price_psf'].median()
    return summary.join(median_psf.rename('median_residential_psf'))


def export_summaries(df, output):
    group_summary(df, 'year').to_csv(output / 'annual.csv')

    sales_2025 = df[df['year'] == 2025]
    columns = [
        'area_name_en', 'property_type_label', 'reg_type_label',
        'procedure_name_en', 'usage_label', 'rooms_bucket',
    ]
    for column in columns:
        summary = group_summary(sales_2025, column, include_missing=True)
        summary.sort_values('transactions', ascending=False).to_csv(
            output / f'2025_{column}.csv'
        )

    # Compare areas with at least 100 eligible transactions in both years.
    eligible = df[df['year'].isin([2024, 2025]) & df['price_eligible']]
    comparison = eligible.groupby(['area_name_en', 'year'])['price_psf'].agg(
        ['size', 'median']
    ).unstack('year')
    comparison.columns = [f'{metric}_{year}' for metric, year in comparison.columns]
    comparison = comparison.dropna()
    comparison = comparison[
        (comparison['size_2024'] >= 100) & (comparison['size_2025'] >= 100)
    ].copy()
    comparison['median_psf_change'] = (
        comparison['median_2025'] / comparison['median_2024'] - 1
    )
    comparison['volume_change'] = comparison['size_2025'] / comparison['size_2024'] - 1
    comparison.sort_values('median_psf_change', ascending=False).to_csv(
        output / 'area_comparison.csv'
    )


def export_data(df, output):
    area_dim = df[['area_id', 'area_name_en']].drop_duplicates()
    area_dim.sort_values('area_id').to_csv(output / 'dim_area.csv', index=False)

    dates = pd.DataFrame({
        'date': pd.date_range(df['instance_date'].min(), df['instance_date'].max())
    })
    dates['year'] = dates['date'].dt.year
    dates['month'] = dates['date'].dt.to_period('M').astype(str)
    dates.to_csv(output / 'dim_date.csv', index=False)

    fact_sales = df.drop(columns=['area_name_en', 'year', 'month'])
    fact_sales.to_csv(output / 'fact_sales.csv', index=False, date_format='%Y-%m-%d')


def run(path, output, write_data=True):
    output.mkdir(parents=True, exist_ok=True)
    df, missing_values = prepare(path)
    result = metrics(df)

    check_annual_totals(df)
    write_quality_report(df, missing_values, path, output)
    (output / 'metrics.json').write_text(json.dumps(result, indent=2))
    export_summaries(df, output)

    if write_data:
        export_data(df, output)

    print(json.dumps(result, indent=2))
    return df


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('source', type=Path)
    parser.add_argument('--output', type=Path, default=ROOT / 'data' / 'processed')
    parser.add_argument('--audit-only', action='store_true')
    args = parser.parse_args()

    run(args.source, args.output, write_data=not args.audit_only)
