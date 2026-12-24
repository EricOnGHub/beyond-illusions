"""Refresh the public WDI cache explicitly; then rebuild and validate the website.
Run from any directory: python scripts/refresh_country_indicators.py
The existing data cache is not overwritten unless all requests succeed.
"""
import json, concurrent.futures, subprocess
from pathlib import Path
from datetime import date
from zoneinfo import ZoneInfo
from datetime import datetime
ROOT=Path(__file__).resolve().parents[1]
profiles=json.loads((ROOT/'data/country-profiles.json').read_text(encoding='utf-8'))
codes=';'.join(sorted({p['code'] for p in profiles.values()}))
today=datetime.now(ZoneInfo('America/Los_Angeles')).date()
first_year=today.year-6
last_year=today.year
metrics={
 'NY.GDP.MKTP.CD':'GDP (current US$)',
 'SP.POP.TOTL':'Population',
 'NY.GDP.PCAP.CD':'GDP per capita (current US$)',
 'NY.GDP.MKTP.KD.ZG':'Real GDP growth',
 'FP.CPI.TOTL.ZG':'Consumer price inflation',
 'NE.TRD.GNFS.ZS':'Trade (% of GDP)',
 'BX.KLT.DINV.WD.GD.ZS':'Foreign direct investment, net inflows (% of GDP)',
 'BN.CAB.XOKA.GD.ZS':'Current account balance (% of GDP)',
 'NE.EXP.GNFS.ZS':'Exports of goods and services (% of GDP)',
 'NE.IMP.GNFS.ZS':'Imports of goods and services (% of GDP)',
 'SL.UEM.TOTL.ZS':'Unemployment (% of labor force, modeled ILO estimate)',
 'FI.RES.TOTL.CD':'Total reserves, including gold (current US$)',
 'BX.TRF.PWKR.DT.GD.ZS':'Personal remittances received (% of GDP)',
 'GC.DOD.TOTL.GD.ZS':'Central government debt (% of GDP)',
 'IT.NET.USER.ZS':'Individuals using the Internet (% of population)',
 'EG.ELC.ACCS.ZS':'Access to electricity (% of population)'
}
def get(url):
 return json.loads(subprocess.check_output(['curl','-fLsS','--retry','1','--max-time','24',url]))
def fetch(code):
 url=f'https://api.worldbank.org/v2/country/{codes}/indicator/{code}?format=json&date={first_year}:{last_year}&per_page=1000'
 d=get(url)
 assert isinstance(d,list) and len(d)>1 and d[0]['pages']==1,(code,d[0])
 vals={}
 for row in d[1]:
  k=row['countryiso3code'];v=row['value']
  if v is not None: vals.setdefault(k,[]).append({'year':int(row['date']),'value':v})
 for k,rows in vals.items(): rows.sort(key=lambda x:x['year'])
 print(code,len(vals),d[0].get('lastupdated'),flush=True)
 return code,{'sourceUpdated':d[0].get('lastupdated'),'values':vals}
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:
 f={ex.submit(fetch,c):c for c in metrics}
 data={}
 for fut in concurrent.futures.as_completed(f):
  try: k,v=fut.result();data[k]=v
  except Exception as exc: raise RuntimeError(f'Unable to refresh {f[fut]}') from exc
meta=get(f'https://api.worldbank.org/v2/country/{codes}?format=json&per_page=100')
countries={r['id']:{'capital':r['capitalCity'],'region':r['region']['value'],'incomeGroup':r['incomeLevel']['value'],'iso2':r['iso2Code']} for r in meta[1]}
assert set(countries)==set(codes.split(';')) and set(data)==set(metrics), 'Incomplete data refresh'
target=ROOT/'data/country-indicators.json'
cache={'source':'World Bank World Development Indicators','retrieved':today.isoformat(),'period':f'{first_year}–{last_year}','countries':countries,'indicators':{k:data[k] for k in metrics}}
tmp=target.with_suffix('.tmp')
tmp.write_text(json.dumps(cache,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
tmp.replace(target)
print('Saved',len(countries),'countries',len(data),'indicators')
