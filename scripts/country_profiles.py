"""Render research profiles from the reviewed editorial notes and cached World Bank observations."""
import html
import json
from pathlib import Path
from datetime import date

ROOT = Path(__file__).resolve().parents[1]
PROFILE_DATA = json.loads((ROOT / 'data/country-profiles.json').read_text(encoding='utf-8'))
SNAPSHOT = json.loads((ROOT / 'data/country-indicators.json').read_text(encoding='utf-8'))
E = lambda v: html.escape(str(v), quote=True)
METRICS = {
    'NY.GDP.MKTP.CD': ('GDP', 'money', 'Current US dollars'),
    'SP.POP.TOTL': ('Population', 'number', 'People'),
    'NY.GDP.PCAP.CD': ('GDP per capita', 'dollars', 'Current US dollars'),
    'NY.GDP.MKTP.KD.ZG': ('Real GDP growth', 'percent', 'Annual change'),
    'FP.CPI.TOTL.ZG': ('Inflation', 'percent', 'Consumer prices, annual change'),
    'NE.TRD.GNFS.ZS': ('Trade openness', 'percent', 'Exports plus imports, % of GDP'),
    'BX.KLT.DINV.WD.GD.ZS': ('FDI, net inflows', 'percent', '% of GDP'),
    'BN.CAB.XOKA.GD.ZS': ('Current account balance', 'percent', '% of GDP'),
    'NE.EXP.GNFS.ZS': ('Exports of goods and services', 'percent', '% of GDP'),
    'NE.IMP.GNFS.ZS': ('Imports of goods and services', 'percent', '% of GDP'),
    'SL.UEM.TOTL.ZS': ('Unemployment', 'percent', '% of labor force · modeled ILO estimate'),
    'FI.RES.TOTL.CD': ('Total reserves including gold', 'money', 'Current US dollars'),
    'BX.TRF.PWKR.DT.GD.ZS': ('Personal remittances received', 'percent', '% of GDP'),
    'GC.DOD.TOTL.GD.ZS': ('Central government debt', 'percent', '% of GDP · excludes other levels where applicable'),
    'IT.NET.USER.ZS': ('Internet usage', 'percent', '% of population'),
    'EG.ELC.ACCS.ZS': ('Electricity access', 'percent', '% of population'),
}
HEADLINE = tuple(METRICS)[:6]

def fmt(value, kind):
    if value is None:
        return '—'
    if kind == 'percent':
        return f'{value:,.1f}%'
    if kind == 'dollars':
        return f'${value:,.0f}'
    sign = '−' if value < 0 else ''
    number = abs(value)
    prefix = '$' if kind == 'money' else ''
    for divisor, suffix in [(1e12, 'T'),(1e9,'B'),(1e6,'M'),(1e3,'K')]:
        if number >= divisor:
            return f'{sign}{prefix}{number/divisor:,.2f}{suffix}'
    return f'{sign}{prefix}{number:,.0f}'

def series(code, metric):
    return SNAPSHOT['indicators'].get(metric, {}).get('values', {}).get(code, [])

def source_url(iso2, metric):
    return f'https://data.worldbank.org/indicator/{metric}?locations={iso2}'

def metric_entry(code, iso2, key):
    label,kind,unit=METRICS[key]
    rows=series(code,key)
    year=rows[-1]['year'] if rows else None
    value=rows[-1]['value'] if rows else None
    return label,fmt(value,kind),str(year) if year else 'No data '+SNAPSHOT['period'],unit,source_url(iso2,key)

def profile_body(tag, article_count):
    p=PROFILE_DATA.get(tag)
    if not p:
        return None
    code=p['code']
    m=SNAPSHOT['countries'].get(code,{})
    iso2=m.get('iso2','')
    metadata=''.join(f'<div><dt>{label}</dt><dd>{E(value)}</dd></div>' for label,value in [('Capital (World Bank listing)',m.get('capital','Not listed')),('World Bank region',m.get('region','Not listed').strip()),('Income classification',m.get('incomeGroup','Not listed'))])
    cards=[]
    for key in HEADLINE:
        label,value,year,unit,url=metric_entry(code,iso2,key)
        cards.append(f'<a class="country-metric" href="{E(url)}"><span class="country-metric-label">{E(label)}</span><strong>{E(value)}</strong><span class="meta">{E(year)} · {E(unit)}</span></a>')
    table=[]
    for key in tuple(METRICS)[6:]:
        label,value,year,unit,url=metric_entry(code,iso2,key)
        table.append(f'<tr><th scope="row"><a href="{E(url)}">{E(label)}</a><small>{E(unit)}</small></th><td>{E(value)}</td><td>{E(year)}</td></tr>')
    history=[]
    last_year=int(SNAPSHOT["retrieved"][:4])
    first_year=last_year-5
    for yr in range(first_year,last_year+1):
        vals=[]
        for key in ['NY.GDP.MKTP.CD','NY.GDP.MKTP.KD.ZG','FP.CPI.TOTL.ZG']:
            val=next((r['value'] for r in series(code,key) if r['year']==yr),None)
            vals.append(val)
        if any(v is not None for v in vals):
            history.append(f'<tr><th scope="row">{yr}</th>'+''.join(f'<td>{E(fmt(v,k))}</td>' for v,k in zip(vals,['money','percent','percent']))+'</tr>')
    overview_sections=''.join(f'<div class="profile-note"><h3>{title}</h3><p>{E(p[key])}</p></div>' for title,key in [('Economic structure','economy'),('Trade and capital flows','trade'),('Geopolitical context','geopolitics')])
    watch=''.join(f'<li>{E(w)}</li>' for w in p['watch'])
    updated=SNAPSHOT['retrieved']
    source_dates=sorted({r.get('sourceUpdated','') for r in SNAPSHOT['indicators'].values() if r.get('sourceUpdated')})
    release=source_dates[-1] if source_dates else 'not provided'
    imf='' if code=='CUB' else f'<a class="topic" href="https://www.imf.org/external/datamapper/profile/{E(code)}"><strong>IMF country data</strong><small>Macroeconomic estimates and forecasts</small></a>'
    articles_label='article' if article_count==1 else 'articles'
    return f'''<div class="profile-top"><a class="more" href="../../">← World intelligence map</a><a class="more" href="#country-articles">{article_count} related {articles_label} ↓</a></div><section class="profile-overview panel"><p class="profile-intro">{E(p['overview'])}</p><dl class="profile-metadata">{metadata}</dl></section>
<section class="section" id="macro"><div class="heading"><h2>Economic snapshot</h2><span class="meta">Latest available annual observations</span></div><div class="country-metrics">{''.join(cards)}</div><p class="status">World Bank World Development Indicators · retrieved {E(updated)} · source update {E(release)}. Figures are historical observations, not live market prices. Dates may differ across indicators; a dash indicates no reported value in the retrieved period.</p></section>
<section class="section"><div class="heading"><h2>Economic and geopolitical context</h2><span class="meta">Beyond Illusions research guide</span></div><div class="profile-notes">{overview_sections}</div><div class="profile-watch"><h3>What to monitor</h3><ul>{watch}</ul></div><p class="status">These analytical themes identify areas for further research; they are not forecasts or investment recommendations. <a href="{E(p['source'])}">Country background source</a>.</p></section>
<section class="section"><div class="heading"><h2>Trade, investment and development indicators</h2></div><div class="profile-table-scroll"><table class="profile-table"><thead><tr><th scope="col">Indicator and unit</th><th scope="col">Latest value</th><th scope="col">Year</th></tr></thead><tbody>{''.join(table)}</tbody></table></div><p class="status">Net FDI measures flows, not accumulated investment. Central government debt is not equivalent to general government debt. Select any indicator for the underlying World Bank data.</p></section>
<section class="section"><div class="heading"><h2>Recent economic history</h2><span class="meta">Annual observations · {first_year} onward</span></div><div class="profile-table-scroll"><table class="profile-table profile-history"><thead><tr><th scope="col">Year</th><th scope="col">Nominal GDP (US$)</th><th scope="col">Real GDP growth</th><th scope="col">Inflation</th></tr></thead><tbody>{''.join(history) if history else '<tr><td colspan="4">No observations in this period</td></tr>'}</tbody></table></div><p class="status">Nominal GDP in current US dollars can change due to exchange rates and prices; real GDP growth measures inflation-adjusted output. Missing observations are not estimates.</p></section>
<section class="section"><div class="heading"><h2>Research sources</h2></div><div class="topic-grid"><a class="topic" href="https://data.worldbank.org/country/{E(code)}"><strong>World Bank country data</strong><small>Development and economic indicators</small></a><a class="topic" href="{E(p['source'])}"><strong>Country background</strong><small>Economic structure and policy context</small></a>{imf}<a class="topic" href="https://www.wto.org/english/res_e/statis_e/trade_profiles_list_e.htm"><strong>WTO trade profiles</strong><small>Trading partners, goods and services</small></a><a class="topic" href="https://unctadstat.unctad.org/"><strong>UN Trade and Development</strong><small>Investment and international trade research</small></a></div></section>'''
