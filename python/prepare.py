"""Reproduce the cleaned dataset and audited metrics from the supplied CSV or ZIP."""
import argparse, hashlib, json, sqlite3
from pathlib import Path
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
SOURCE_COLS=['transaction_id','instance_date','reg_type_label','area_id','area_name_en','project_name','master_project_name','building_name','property_type_label','property_sub_type','usage_label','rooms_bucket','has_parking','area_sqm','price_aed','price_psf','procedure_id','procedure_name_en','is_pre_registration','quality_flags']

def prepare(path):
    d=pd.read_csv(path,dtype={'transaction_id':'string'},low_memory=False)
    assert set(SOURCE_COLS)==set(d.columns), 'Unexpected source schema'
    d['instance_date']=pd.to_datetime(d.instance_date,format='%Y-%m-%d',errors='raise')
    assert d.transaction_id.notna().all() and d.transaction_id.is_unique
    assert d.price_aed.notna().all() and d.price_aed.gt(0).all()
    assert d.area_sqm.dropna().gt(0).all()
    assert d.groupby('area_id').area_name_en.nunique().le(1).all()
    assert d.reg_type_label.eq('Off-Plan').eq(d.is_pre_registration).all()
    nulls=d.isna().sum().to_dict()
    d['area_id']=d.area_id.fillna(0).astype('int64')
    d['area_name_en']=d.area_name_en.fillna('Unknown')
    d['rooms_bucket']=d.rooms_bucket.astype('Int64')
    d['price_eligible']=(d.quality_flags.eq(0)&d.property_type_label.isin(['Unit','Villa'])&d.usage_label.eq('Residential')&d.price_psf.gt(0))
    d['year']=d.instance_date.dt.year
    d['month']=d.instance_date.dt.to_period('M').astype(str)
    return d,nulls

def metrics(d):
    def summary(x):
        return {'transactions':len(x),'value_aed':int(x.price_aed.sum()),'median_price_aed':float(x.price_aed.median()),'eligible_psf_rows':int(x.price_eligible.sum()),'median_residential_psf':float(x.loc[x.price_eligible,'price_psf'].median()),'off_plan_share':float(x.reg_type_label.eq('Off-Plan').mean()),'flagged_rows':int(x.quality_flags.ne(0).sum())}
    a=d[d.year==2025]; b=d[d.year==2024]; c=d[d.year==2026]; p=d[d.instance_date.between('2025-01-01','2025-12-07')]
    return {'all':summary(d),'2024':summary(b),'2025':summary(a),'2026_through_dec7':summary(c),'2025_through_dec7':summary(p),'2025_count_growth':len(a)/len(b)-1,'2025_value_growth':a.price_aed.sum()/b.price_aed.sum()-1,'2025_psf_growth':a.loc[a.price_eligible,'price_psf'].median()/b.loc[b.price_eligible,'price_psf'].median()-1,'2026_matched_count_growth':len(c)/len(p)-1,'2026_matched_value_growth':c.price_aed.sum()/p.price_aed.sum()-1}

def run(path,output,write_data=True):
    output.mkdir(parents=True,exist_ok=True)
    d,nulls=prepare(path)
    result=metrics(d)
    # Independent SQL aggregation against the same record grain; no PostgreSQL-specific functions assumed here.
    with sqlite3.connect(':memory:') as conn:
        d[['year','price_aed','price_eligible']].to_sql('sales',conn,index=False)
        for y,n,v,e in conn.execute('SELECT year, COUNT(*), SUM(price_aed), SUM(price_eligible) FROM sales GROUP BY year'):
            x=d[d.year==y]; assert (n,v,e)==(len(x),int(x.price_aed.sum()),int(x.price_eligible.sum()))
    quality={'rows':len(d),'columns_original':len(SOURCE_COLS),'first_date':str(d.instance_date.min().date()),'last_date':str(d.instance_date.max().date()),'duplicate_ids':int(d.transaction_id.duplicated().sum()),'nulls_original':nulls,'quality_flag_counts':{str(k):int(v) for k,v in d.quality_flags.value_counts().items()},'distinct_known_areas':int(d.loc[d.area_id.ne(0),'area_id'].nunique()),'reconciliation':'SQLite annual row counts, value and eligible counts match Pandas exactly','source_sha256':hashlib.file_digest(open(path,'rb'),'sha256').hexdigest()}
    (output/'quality.json').write_text(json.dumps(quality,indent=2))
    (output/'metrics.json').write_text(json.dumps(result,indent=2))
    d.groupby('year').agg(transactions=('transaction_id','size'),value_aed=('price_aed','sum'),median_price_aed=('price_aed','median')).join(d[d.price_eligible].groupby('year').price_psf.median().rename('median_residential_psf')).to_csv(output/'annual.csv')
    a=d[d.year==2025]
    for col in ['area_name_en','property_type_label','reg_type_label','procedure_name_en','usage_label','rooms_bucket']:
        a.groupby(col,dropna=False).agg(transactions=('transaction_id','size'),value_aed=('price_aed','sum'),median_price_aed=('price_aed','median')).join(a[a.price_eligible].groupby(col,dropna=False).price_psf.median().rename('median_residential_psf')).sort_values('transactions',ascending=False).to_csv(output/f'2025_{col}.csv')
    # Comparable full-year area cohorts; price movements remain mix-sensitive, not appreciation.
    s=d[d.year.isin([2024,2025]) & d.price_eligible].groupby(['area_name_en','year']).price_psf.agg(['size','median']).unstack('year')
    s.columns=[f'{a}_{b}' for a,b in s.columns]; s=s.dropna(); s=s[(s.size_2024>=100)&(s.size_2025>=100)].copy();s['median_psf_change']=s.median_2025/s.median_2024-1;s['volume_change']=s.size_2025/s.size_2024-1;s.sort_values('median_psf_change',ascending=False).to_csv(output/'area_comparison.csv')
    if write_data:
        d[['area_id','area_name_en']].drop_duplicates().sort_values('area_id').to_csv(output/'dim_area.csv',index=False)
        dates=pd.DataFrame({'date':pd.date_range(d.instance_date.min(),d.instance_date.max())});dates['year']=dates.date.dt.year; dates['month']=dates.date.dt.to_period('M').astype(str); dates.to_csv(output/'dim_date.csv',index=False)
        d.drop(columns=['area_name_en','year','month']).to_csv(output/'fact_sales.csv',index=False,date_format='%Y-%m-%d')
    print(json.dumps(result,indent=2)); return d

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('--output',type=Path,default=ROOT/'data'/'processed');p.add_argument('--audit-only',action='store_true');a=p.parse_args();run(a.source,a.output,not a.audit_only)
