from pathlib import Path
import pandas as pd
import json
ROOT=Path(__file__).resolve().parent
out=ROOT/'results'; out.mkdir(exist_ok=True)
reports=pd.read_csv(ROOT/'data/adverse_event_reports.csv')
terms=pd.read_csv(ROOT/'data/practice_term_list.csv')
listed={
'Velunex':'Dizziness,Headache,Peripheral oedema,Flushing,Palpitations,Hypotension,Fatigue',
'Corathin':'Myalgia,Headache,Nausea,Hepatic enzyme increased,Constipation,Arthralgia,Rhabdomyolysis',
'Dapralin':'Hypoglycaemia,Weight increased,Nausea,Dizziness,Rash',
'Kymzora':'Nausea,Vomiting,Diarrhoea,Constipation,Decreased appetite,Injection site reaction,Dyspepsia,Hypoglycaemia',
'Felbrona':'Diarrhoea,Nausea,Abdominal pain,Rash,Urticaria,Taste disturbance,Hypersensitivity',
'Lomarex':'Dyspepsia,Abdominal pain,Nausea,Oedema,Rash,Gastrointestinal haemorrhage,Hypertension',
'Ostiva':'Nausea,Insomnia,Headache,Dizziness,Somnolence,Sexual dysfunction,Hyponatraemia',
'Tesorin':'Somnolence,Dry mouth,Headache,Fatigue'}
normalize=lambda s: str(s).strip().casefold()
mapping={}
for row in terms.itertuples():
    for variant in [row.practice_term]+row.common_spellings_seen.split(';'):
        key=normalize(variant)
        assert key not in mapping or mapping[key]==row.practice_term
        mapping[key]=row.practice_term
pd.DataFrame(mapping.items(),columns=['normalized_variant','practice_term']).to_csv(out/'reaction_mapping.csv',index=False)
raw_count=len(reports); duplicates=int(reports.duplicated('report_id').sum())
reports=reports.drop_duplicates('report_id').copy()
for col in reports.select_dtypes('object'):
    reports[col]=reports[col].str.strip()
reports['product']=reports['product'].str.title()
reports['serious']=reports['serious'].str.title()
reports['outcome']=reports['outcome'].str.capitalize()
reports['receive_date']=pd.to_datetime(reports['receive_date'],errors='coerce')
assert reports['receive_date'].notna().all()
assert reports['product'].isin(listed).all()
assert reports['serious'].isin(['Yes','No']).all()
assert reports['age_group'].isin(['18-30','31-45','46-60','61-75','75+','Unknown']).all()
assert reports['outcome'].isin(['Recovered','Recovering','Not recovered','Unknown','Fatal']).all()
assert reports.loc[reports.serious=='Yes','seriousness_criterion'].notna().all()
reports['reaction']=reports.reaction_reported.map(lambda x:mapping.get(normalize(x),'Unmapped: '+str(x)))
reports['serious_flag']=reports.serious.eq('Yes').astype(int)
reports['seriousness_criterion']=reports.seriousness_criterion.fillna('Not applicable')
reports['month']=reports.receive_date.dt.strftime('%Y-%m')
reports['listed']=reports.apply(lambda r:'Unmapped' if r.reaction.startswith('Unmapped:') else ('Listed' if r.reaction in listed[r['product']].split(',') else 'Unlisted'),axis=1)
products=reports.groupby('product').serious_flag.agg(reports='size',serious='sum').reset_index().sort_values('reports',ascending=False)
products['serious_pct']=(100*products.serious/products.reports).round(2)
pairs=reports.groupby(['product','reaction','listed']).serious_flag.agg(reports='size',serious='sum').reset_index().sort_values(['reports','product','reaction'],ascending=[False,True,True])
pairs['serious_pct']=(100*pairs.serious/pairs.reports).round(2)
pt=reports['product'].value_counts(); rt=reports.reaction.value_counts(); n=len(reports)
def prr(r):
    other=rt[r.reaction]-r.reports
    return round((r.reports/pt[r['product']])/(other/(n-pt[r['product']])),2) if other else None
pairs['prr']=pairs.apply(prr,axis=1)
screen=pairs[(pairs.listed=='Unlisted')&(pairs.reports>=3)&(pairs.prr>=2)].sort_values(['serious','reports'],ascending=False)
for name,frame in [('cleaned_reports',reports),('product_summary',products),('drug_reaction_pairs',pairs),('review_candidates',screen)]: frame.to_csv(out/(name+'.csv'),index=False)
unmapped=int(reports.reaction.str.startswith('Unmapped:').sum())
summary=dict(total=n,serious=int(reports.serious_flag.sum()),unmapped=unmapped,duplicates=duplicates,products=products.to_dict('records'),pairs=pairs.astype(object).where(pd.notna(pairs),None).to_dict('records'),screen=screen.astype(object).where(pd.notna(screen),None).to_dict('records'),months=reports.month.value_counts().sort_index().to_dict(),outcomes=reports.outcome.value_counts().to_dict(),reporters=reports.reporter_type.value_counts().to_dict())
(ROOT/'dashboard-data.js').write_text('const DATA = '+json.dumps(summary,allow_nan=False)+';')
print(products.to_string(index=False)); print(pairs.head(15).to_string(index=False)); print(screen.to_string(index=False)); print('Unmapped',unmapped,'duplicates',duplicates)
