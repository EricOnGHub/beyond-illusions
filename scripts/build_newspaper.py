"""Regenerate the public newspaper from the approved article manifest.
Usage: python scripts/build_newspaper.py [path/to/private/substack-export.zip]
Without an export, use preserved published article bodies and website-native sources.
An export is only needed for new Substack imports; only explicitly public posts are imported.
No subscriber lists, unpublished posts or paid-only posts are copied.
Requires lxml. Existing URLs are retained.
"""
import csv, io, json, math, re, sys, zipfile, html
from pathlib import Path
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from urllib.parse import quote, urlparse
from lxml import html as lh
from global_south import REGIONS, REGION_SLUGS, classify
from editorial_series import series_catalog
from country_profiles import profile_body
from newsletter import panel as newsletter_panel, rss as newsletter_rss, preferences_section
ROOT=Path(__file__).resolve().parent.parent
from site_metadata import CONFIG, SITE, seo_head, update_static_head
READING_LIST_ENABLED=CONFIG.get("features",{}).get("readingList",True)
NEWSLETTER_ENABLED=CONFIG.get("features",{}).get("newsletter",True)
ARTICLE_TAGS_ENABLED=CONFIG.get("features",{}).get("articleTags",True)
ARTICLE_TEXT_SIZE_ENABLED=CONFIG.get("features",{}).get("articleTextSize",True)
ARTICLE_AUDIO_ENABLED=CONFIG.get("features",{}).get("articleAudio",True)
E=lambda v:html.escape(str(v or ''),quote=True)
data=[classify(a) for a in json.loads((ROOT/'data/substack.json').read_text())]
if len(sys.argv)>2:raise SystemExit('Usage: build_newspaper.py [private-export.zip]')
z=zipfile.ZipFile(sys.argv[1]) if len(sys.argv)==2 else None
rows={}
if z:
 rows={r['title'].strip():r for r in csv.DictReader(io.StringIO(z.read('posts.csv').decode('utf-8-sig'))) if r['is_published'].lower()=='true' and r['audience']=='everyone'}
# Preserve independently maintained application pages and avoid unnecessary file writes.
STATIC_PAGES={'dashboard/index.html','reading/index.html','research/index.html','podcast/index.html','about/index.html'}

def output(path,body):
 p=ROOT/path
 if p.exists() and (path in STATIC_PAGES or p.read_text(encoding='utf-8')==body):return
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(body,encoding='utf-8')
def slug(s):return re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')
def day(a):return parsedate_to_datetime(a['date']).strftime('%b %d, %Y')
def iso(a):return parsedate_to_datetime(a['date']).isoformat()
def taglist(a):return list(dict.fromkeys(v for vs in a.get('tags',{}).values() for v in vs))
def url(base,p):return base+p
def q(v):return quote(v,safe='')
def link(base,p,label,cls=''):return f'<a class="{cls}" href="{E(url(base,p))}">{E(label)}</a>'
def card(a,b=''):
 return f'<article class="story"><span class="kicker">{E(a["category"])}</span><h3>{link(b,a["page"],a["title"])}</h3><p>{E(a["description"])}</p><div class="meta">{day(a)} · {a["readMinutes"]} min read</div></article>'
def section(title,items,b='',more=None):
 return f'<section class="section"><div class="heading"><h2>{E(title)}</h2>{link(b,more,"View all →","more") if more else ""}</div><div class="tiles">{"".join(card(a,b) for a in items)}</div></section>'
def clean(raw):
 root=lh.fragment_fromstring(raw,create_parent='div')
 allowed={'p','h2','h3','h4','h5','h6','strong','b','i','em','u','s','del','blockquote','ul','ol','li','a','br','hr','table','thead','tbody','tr','th','td','sup','sub','code','pre','figure','figcaption','div','span'}
 for n in list(root.iterdescendants()):
  if not isinstance(n.tag,str): n.drop_tree();continue
  if n.tag in {'script','style','iframe','object','embed','img','video','audio','button','form','input','svg','noscript','picture','source'}:n.drop_tree();continue
  if n.tag not in allowed:n.drop_tag();continue
  attrs=dict(n.attrib);n.attrib.clear()
  if n.tag=='a':
   h=attrs.get('href','')
   if urlparse(h).scheme in ('https','http'):n.set('href',h);n.set('rel','noopener noreferrer')
  if n.tag in ('th','td'):
   for k in ('rowspan','colspan'):
    if attrs.get(k,'').isdigit():n.set(k,attrs[k])
 headings=[]
 for i,n in enumerate(root.xpath('.//h2|.//h3|.//h4')):
  val=n.text_content().strip()
  if val: n.set('id',f'section-{i+1}');headings.append((f'section-{i+1}',val))
 paragraphs=[' '.join(n.text_content().split()) for n in root.xpath('.//p') if len(n.text_content().split())>16]
 text=' '.join(root.text_content().split())
 return (root.text or '')+''.join(lh.tostring(n,encoding='unicode',method='html') for n in root),headings,paragraphs,text
for a in data:
 row={}
 if a.get('source')=='website':
  source=(ROOT/a['sourceFile']).resolve()
  if not source.is_relative_to((ROOT/'content').resolve()):raise ValueError('Invalid native article source')
  body,heads,paras,txt=clean(source.read_text(encoding='utf-8'))
 elif z:
  row=rows.get(a['title'].strip())
  if not row:raise ValueError('No public match: '+a['title'])
  body,heads,paras,txt=clean(z.read('posts/'+row['post_id']+'.html').decode('utf-8'))
 else:
  # Only previously approved articles with existing on-site full text may be reused.
  existing=(ROOT/a['page']/'index.html').resolve()
  if not existing.is_relative_to((ROOT/'articles').resolve()) or not existing.is_file():
   raise ValueError('Missing preserved public article; supply an approved Substack export: '+a['title'])
  blocks=lh.parse(str(existing)).xpath('//*[contains(concat(" ",normalize-space(@class)," ")," article-text ")]')
  if len(blocks)!=1:raise ValueError('Missing existing full article: '+a['title'])
  block=blocks[0]
  raw=(block.text or '')+''.join(lh.tostring(n,encoding='unicode',method='html') for n in block)
  body,heads,paras,txt=clean(raw)
 if len(txt.split())<100:raise ValueError('Short article: '+a['title'])
 a['body'],a['headings'],a['passages'],a['searchText']=body,heads,paras,txt
 a['readMinutes']=max(1,math.ceil(len(txt.split())/220))
 if a['description'].strip().lower().startswith('by eric') or not a['description'].strip():
  a['description']=row.get('subtitle','').strip() or (paras[0][:240].rsplit(' ',1)[0]+'…' if paras else a['title'])
data.sort(key=lambda a:parsedate_to_datetime(a['date']),reverse=True)
series_groups=series_catalog(data)
series_by_name={g['name']:g for g in series_groups}
def section_nav(base,path=''):
 nav=[('','Home'),('global-south/','Global South'),('geopolitics/','Geopolitics'),('economics/','Economics'),('archive/?category=Capital%20Flows','Capital Flows'),('archive/?category=Industries','Industries'),('archive/?category=Law%20%26%20Policy','Law & Policy'),('intelligence/','Intelligence'),('dashboard/','Data'),('series/','Series'),('research/','Research'),('podcast/','Podcast')]
 items=[]
 for url_,label in nav:
  if url_=='global-south/':
   current=' aria-current="page"' if path==url_ else ' aria-current="location"' if path.startswith(url_) else ''
   items.append(f'<a class="primary-section" href="{E(base+url_)}"{current}>{E(label)}</a>')
  elif url_ in ('geopolitics/','economics/') and path==url_:
   items.append(f'<a href="{E(base+url_)}" aria-current="page">{E(label)}</a>')
  else:items.append(link(base,url_,label))
 return '<nav class="nav" aria-label="Sections"><div class="wrap">'+''.join(items)+'</div></nav>'
def gs_path(region=None):
 return 'global-south/'+(REGION_SLUGS[region]+'/' if region else '')
def gs_matches(region=None):
 return [a for a in data if a['globalSouth'] and (region is None or region in a['globalSouthRegions'])]
def gs_region_nav(base,active=None):
 items=[]
 for region in (None,*REGIONS):
  title=region or 'All Global South'
  current=' aria-current="page"' if region==active else ''
  items.append(f'<a href="{E(base+gs_path(region))}"{current}>{E(title)} <span>{len(gs_matches(region))}</span></a>')
 return '<nav class="gs-region-nav" aria-label="Global South regions">'+''.join(items)+'</nav>'
def gs_region_links(a,base):
 if not a['globalSouth']:return ''
 return '<nav class="gs-context" aria-label="Article section">'+link(base,gs_path(),'Global South','gs-context-parent')+''.join(link(base,gs_path(region),region,'gs-context-region') for region in a['globalSouthRegions'])+'</nav>'
def gs_card(a,base):
 return '<article class="story gs-story">'+gs_region_links(a,base)+f'<h3>{link(base,a["page"],a["title"])}</h3><p>{E(a["description"])}</p><div class="meta">{E(a["category"])} · {day(a)} · {a["readMinutes"]} min read</div></article>'
def gs_intro(title,desc,base,active):
 return f'<section class="gs-intro"><h1>{E(title)}</h1><p class="dek">{E(desc)}</p>{gs_region_nav(base,active)}</section>'
def gs_region_cards(base):
 cards=[]
 for region in REGIONS:
  items=gs_matches(region)
  # Prefer a region-specific latest story over a cross-regional story for the overview.
  latest=next((a for a in items if a['globalSouthRegions']==[region]),items[0] if items else None)
  featured=('<div class="gs-featured"><a href="'+E(base+latest['page'])+'">'+E(latest['title'])+'</a><span class="meta">'+day(latest)+'</span></div>') if latest else ''
  cards.append(f'<article class="gs-region"><a class="gs-region-link" href="{E(base+gs_path(region))}"><h3>{E(region)}</h3><span>{len(items)} {"article" if len(items)==1 else "articles"}</span></a>{featured}</article>')
 return '<div class="gs-region-grid">'+''.join(cards)+'</div>'
def gs_hub_preview():
 return '<section class="gs-home" id="global-south"><div class="heading"><div><h2>'+link('',gs_path(),'Global South')+'</h2></div>'+link('',gs_path(),'Explore all '+str(len(gs_matches()))+' articles','more')+'</div>'+gs_region_cards('')+'</section>'
def series_part_card(a,base):
 return f'<article class="story series-story"><span class="kicker">Part {a["seriesPart"]} · {E(a["category"])}</span><h3>{link(base,a["page"],a["title"])}</h3><p>{E(a["description"])}</p><div class="meta">{day(a)} · {a["readMinutes"]} min read</div></article>'
def series_preview(group,base,limit=None):
 items=group['parts'][:limit] if limit else group['parts']
 return '<section class="section series-preview"><div class="heading"><h2>'+link(base,group['path'],group['name'])+'</h2>'+link(base,group['path'],'Read the series','more')+'</div><p>'+E(group['description'])+'</p><div class="tiles">'+''.join(series_part_card(a,base) for a in items)+'</div></section>'
def article_series_header(a,base):
 group=series_by_name.get(a.get('series'))
 if not group:return ''
 items=[]
 for part in group['parts']:
  current=' aria-current="page"' if part['page']==a['page'] else ''
  items.append(f'<a href="{E(base+part["page"])}"{current}>Part {part["seriesPart"]}</a>')
 return '<div class="series-context"><p>'+link(base,group['path'],group['name'],'more')+f' · Part {a["seriesPart"]} of {group["total"]}</p><nav class="series-part-nav" aria-label="Series parts">'+''.join(items)+'</nav></div>'
def article_series_footer(a,base):
 group=series_by_name.get(a.get('series'))
 if not group:return ''
 parts=group['parts'];i=next(i for i,p in enumerate(parts) if p['page']==a['page'])
 previous=parts[i-1] if i else None
 following=parts[i+1] if i+1<len(parts) else None
 items=[]
 if previous:items.append('<a data-series-direction="previous" href="'+E(base+previous['page'])+'"><span class="kicker">Previous · Part '+str(previous['seriesPart'])+'</span><strong>'+E(previous['description'])+'</strong></a>')
 if following:items.append('<a data-series-direction="next" href="'+E(base+following['page'])+'"><span class="kicker">Next · Part '+str(following['seriesPart'])+'</span><strong>'+E(following['description'])+'</strong></a>')
 return '<nav class="series-traversal" aria-label="Continue the series"><div class="heading"><h2>Continue the series</h2>'+link(base,group['path'],'All installments','more')+'</div><div class="series-traversal-grid">'+''.join(items)+'</div></nav>'
def shared_header(base,body_class=''):
 classes=[x for x in body_class.split() if x!='reading-list-disabled']
 if not READING_LIST_ENABLED:classes.append('reading-list-disabled')
 body_attrs=' class="'+E(' '.join(classes))+'"' if classes else ''
 tools=[]
 if READING_LIST_ENABLED:tools.append(link(base,'reading/','My reading list'))
 if NEWSLETTER_ENABLED:tools.append(link(base,"newsletter/","Subscribe to our newsletter","newsletter-cta"))
 utility_class='utility' if tools else 'utility no-reader-tools'
 utility_links='<div>'+' &nbsp;·&nbsp; '.join(tools)+'</div>' if tools else ''
 subscribe=link(base,"newsletter/","Subscribe","btn gold newsletter-subscribe") if NEWSLETTER_ENABLED else ''
 return f'''<body{body_attrs}><a class="skip" href="#main">Skip to content</a><div class="{utility_class}"><div class="wrap"><span class="edition-label">INDEPENDENT ECONOMIC & GLOBAL AFFAIRS ANALYSIS</span>{utility_links}</div></div><header class="mast"><div class="wrap mast-inner"><span class="edition-label">FACTS · CONTEXT · ANALYSIS</span><a class="mast-brand" href="{base or './'}"><img src="{base}assets/globe.svg" alt=""><span class="wordmark">Beyond Illusions</span></a><div class="mast-tools"><button class="icon" id="search-toggle" aria-expanded="false" aria-controls="site-search">Search</button>{subscribe}</div></div><p class="tagline">Decoding the World—One Event at a Time</p></header>'''
def shell(title,desc,path,base,content,article=None):
 head=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#081a2a"><meta name="site-root" content="{E(base or './')}">{seo_head(title,desc,path,article)}<link rel="icon" href="{base}assets/globe.svg"><link rel="manifest" href="{base}manifest.webmanifest"><link rel="alternate" type="application/rss+xml" title="Beyond Illusions Newsletter" href="{base}newsletter.xml"><link rel="stylesheet" href="{base}premium.css?v=10"><script defer src="{base}premium.js?v={3 if article else 2}"></script></head>'''
 header=shared_header(base)+f'''{section_nav(base,path)}<div class="searchbar" id="site-search" hidden><form class="wrap" action="{base}archive/"><label for="global-q">Search articles</label><input id="global-q" name="q" type="search" placeholder="Countries, industries, people, topics…"><button class="btn dark">Search</button></form></div>'''
 footer=f'''<footer class="foot"><div class="wrap"><div><strong>Beyond Illusions</strong><p>Independent analysis by Eric Sarabia, Esq.</p></div><div>{link(base,'about/','About & editorial standards')}{link(base,'research/','Research library')}{link(base,'sitemap.xml','Sitemap')}<a href="https://beyondillusions.substack.com/">Substack</a><p><button class="icon" id="theme">Dark mode</button></p></div></div></footer></body></html>'''
 return head+header+f'<main id="main" class="wrap">{content}</main>'+footer
def page(path,title,desc,body,base='../'):
 output(path+'index.html',shell(title,desc,path,base,body))
def heading(title,desc=''):return f'<section class="section"><span class="kicker">Beyond Illusions</span><h1 class="section-title" style="font-size:clamp(34px,5vw,52px)">{E(title)}</h1><p class="dek">{E(desc)}</p></section>'
# Article reading pages
for a in data:
 b='../../';toc='<nav class="toc" aria-label="Article contents"><details open><summary><strong>In this article</strong></summary><ul>'+''.join(f'<li><a href="#{id}">{E(t)}</a></li>' for id,t in a['headings'])+'</ul></details></nav>' if a['headings'] else ''
 tags='<div class="chips">'+''.join(link(b,'archive/?tag='+q(t),t,'chip') for t in taglist(a))+'</div>' if ARTICLE_TAGS_ENABLED else ''
 related=sorted([x for x in data if x is not a],key=lambda x:len(set(taglist(x))&set(taglist(a)))+(x['category']==a['category'])+3*bool(a.get('series') and a.get('series')==x.get('series')),reverse=True)[:3]
 seriesnav=article_series_header(a,b)
 summary=f'<aside class="summary"><span class="kicker">From the article</span><p>{E(a["passages"][0])}</p></aside>' if a['passages'] else ''
 publication_note='Originally published on Beyond Illusions.' if a.get('source')=='website' else f'Originally published on <a href="{E(a["link"])}">Substack</a>. The author’s analysis is reproduced from the public export; original source links are retained.'
 listen_button='' if not ARTICLE_AUDIO_ENABLED or a.get('audioPending') else '''<button class="btn" id="listen" aria-expanded="false" aria-controls="article-audio">Listen</button>'''
 audio_panel='' if not ARTICLE_AUDIO_ENABLED or a.get('audioPending') else f'''<section class="audio-panel" id="article-audio" aria-label="Article audio" hidden><p class="audio-credit">English audio narration · computer-generated voice</p><audio id="narration" controls preload="none" playsinline aria-label="Article narration" src="{b}audio/{E(a['page'].strip('/').split('/')[-1])}.mp3"></audio><div class="audio-actions"><a id="audio-download" href="{b}audio/{E(a['page'].strip('/').split('/')[-1])}.mp3" download>Download MP3</a><button id="voice-fallback" class="btn" type="button">Use device voice</button></div><p id="audio-status" class="status" role="status" aria-live="polite"></p></section><noscript><p><a href="{b}audio/{E(a['page'].strip('/').split('/')[-1])}.mp3">Listen to the article (MP3)</a></p></noscript>'''
 size_buttons='<button class="btn" id="size-down" aria-label="Smaller text">A−</button><button class="btn" id="size-up" aria-label="Larger text">A+</button>' if ARTICLE_TEXT_SIZE_ENABLED else ''
 body=f'''<div class="progress" id="progress"></div><div class="article-shell"><p>{link(b,'archive/','← All analysis','more')}</p><article>{gs_region_links(a,b)}<span class="kicker">{E(a['category'])} · Commentary &amp; analysis</span>{seriesnav}<h1>{E(a['title'])}</h1><p class="dek">{E(a['description'])}</p><div class="meta">By Eric Sarabia, Esq. · {day(a)} · {a['readMinutes']} min read</div><div class="article-tools"><button class="save" data-save="{E(a['page'])}">Save article</button>{size_buttons}{listen_button}<button class="btn" id="print">Print / PDF</button><button class="btn" id="share">Share</button></div>{audio_panel}{tags}{summary}{toc}<div class="article-text" data-page="{E(a['page'])}">{a['body']}</div>{article_series_footer(a,b)}<p class="status">{publication_note}</p></article>{newsletter_panel(CONFIG,"article",b)}<div class="related">{section('Related analysis',related,b,'archive/')}</div></div>'''
 output(a['page']+'index.html',shell(a['title'],a['description'],a['page'],b,body,a))
# archive data and browse
research=[{k:a[k] for k in ['title','description','category','date','page','tags','readMinutes','searchText','passages','globalSouth','globalSouthRegions','seriesPart','seriesTotal'] if k in a} | {'series':a.get('series','')} for a in data]
# Preserve established research file paths and assign stable names to new articles.
old_refs=json.loads((ROOT/'data/research.json').read_text()) if (ROOT/'data/research.json').exists() else []
research_by_page={}
for ref in old_refs:
 if (ROOT/ref).is_file():
  record=json.loads((ROOT/ref).read_text())
  research_by_page[record['page']]=ref
refs=[]
for a in research:
 ref=research_by_page.get(a['page'],f'data/research/{a["page"].strip("/").split("/")[-1]}.json')
 output(ref,json.dumps(a,ensure_ascii=False,separators=(',',':')))
 refs.append(ref)
output('data/research.json',json.dumps(refs))
# Keep original index structure plus verified normalized descriptions and reading times.
output('data/substack.json',json.dumps([{k:v for k,v in a.items() if k not in {'body','headings','passages','searchText'}} for a in data],ensure_ascii=False,indent=2))
categories=sorted(set(a['category'] for a in data))
opts=''.join(f'<option>{E(c)}</option>' for c in categories)
page('archive/','Analysis archive','Browse published Beyond Illusions analysis by category, keyword and editorial tag.',heading('Analysis archive','Search all published articles.')+f'<section class="section"><div class="filters"><input id="q" type="search" aria-label="Search articles" placeholder="Search the full article archive"><select id="category" aria-label="Category"><option value="">All categories</option>{opts}</select><select id="tag" aria-label="Editorial tag"><option value="">All editorial tags</option></select></div><p id="result-count" role="status"></p><div id="archive-results" class="archive-list"><noscript>{"".join(card(a,"../") for a in data)}</noscript></div></section>')
# country/industry/institution topic pages with real editorial tag matches
groups={'countries':'Country intelligence','regions':'Regional intelligence','industries':'Industry intelligence','keyPlayers':'Institutional & key player intelligence','topics':'Law, policy & economic topics'}
topiclinks={};allpages=[]
for group,label in groups.items():
 vals=sorted({t for a in data for t in a['tags'].get(group,[])})
 tlinks=[]
 for t in vals:
  p='intelligence/'+group.lower()+'/'+slug(t)+'/'
  matching=[a for a in data if t in a['tags'].get(group,[])]
  tlinks.append(f'<a class="topic" href="../{p}"><strong>{E(t)}</strong><small>{len(matching)} articles</small></a>')
  country=profile_body(t,len(matching)) if group=='countries' else None
  if country:
   articles=section('Related Beyond Illusions articles',matching,'../../../','archive/?tag='+q(t)).replace('<section class="section">','<section class="section" id="country-articles">',1)
   page(p,t+' country intelligence',f'{t} country intelligence: economic indicators, trade, capital flows, geopolitics and Beyond Illusions analysis.',heading(t,'Country intelligence profile')+country+articles,'../../../')
  else:
   page(p,t+' intelligence',f'Beyond Illusions analysis tagged {t}.',heading(t,label)+f'<p><button class="btn" data-follow="{E(t)}">Follow topic</button></p>'+section('Related analysis',matching,'../../../','archive/?tag='+q(t)),'../../../')
  allpages.append(p)
 topiclinks[group]=''.join(tlinks)
# Country map: source geometry is vendored locally, while coverage is derived from the article manifest.
def country_map():
 world=json.loads((ROOT/'data/world-map.json').read_text())
 counts={t:sum(t in a['tags'].get('countries',[]) for a in data) for t in sorted({t for a in data for t in a['tags'].get('countries',[])})}
 uncovered=[];covered=[];matched=set()
 for f in world['countries']:
  candidates=[f['name'],*f.get('aliases',[])]
  tag=next((t for t in candidates if t in counts),None)
  shape=f'<path d="{E(f["path"])}" fill-rule="evenodd"/>'
  if tag is None:
   uncovered.append(f'<g class="map-uncovered"><title>{E(f["name"])} — no tagged articles yet</title>{shape}</g>')
   continue
  matched.add(tag);n=counts[tag];label=f'{tag} — {n} '+('article' if n==1 else 'articles')
  marker=''
  if f['code'] in {'BEL','NLD','HTI','CUB'}:
   x,y=f['point'];marker=f'<circle class="map-marker" cx="{x}" cy="{y}" r="4"/>'
  covered.append(f'<a class="map-covered" data-country-tag="{E(tag)}" href="../intelligence/countries/{slug(tag)}/" aria-label="{E(label)}"><title>{E(label)}</title>{shape}{marker}</a>')
 total_articles=sum(bool(a['tags'].get('countries')) for a in data)
 return f"""<section class="section country-explorer" id="countries"><div class="heading"><h2>Country intelligence</h2><span class="meta">{len(counts)} countries · {total_articles} country-tagged articles</span></div><p class="map-instruction">Select a highlighted country to explore its intelligence profile, economic context and published analysis.</p><div class="map-frame"><svg class="country-map" viewBox="{E(world['viewBox'])}" xmlns="http://www.w3.org/2000/svg" aria-label="Interactive world map of Beyond Illusions country coverage"><title>Country coverage</title><desc>Gold countries link to their articles. Gray countries have no tagged coverage yet. The country directory below offers an accessible list.</desc>{''.join(uncovered)}{''.join(covered)}</svg></div><div class="map-key"><span><i class="map-key-covered"></i> Published analysis</span><span><i class="map-key-uncovered"></i> No tagged coverage yet</span><span class="map-attribution">Map: <a href="{E(world['sourceUrl'])}">Natural Earth</a> · boundaries are for orientation</span></div><details class="country-directory"><summary>Browse countries by name</summary><div class="topic-grid">{topiclinks['countries']}</div></details></section>"""
page('intelligence/','Global intelligence','Research by country, industry, institution and issue.',heading('Global intelligence','Explore the relationships between global events, institutions, economic interests and law.')+country_map()+''.join(f'<section class="section" id="{group}"><div class="heading"><h2>{E(label)}</h2></div><div class="topic-grid">{topiclinks[group]}</div></section>' for group,label in groups.items() if group!='countries'))
# Permanent crawlable editorial hubs for the three primary reader interests.
def browse_topics(tags,base):
 available={t for a in data for t in a['tags'].get('topics',[])}
 links=[link(base,'intelligence/topics/'+slug(t)+'/',t,'chip') for t in tags if t in available]
 return '<section class="section"><div class="heading"><h2>Explore by topic</h2></div><div class="chips">'+''.join(links)+'</div></section>' if links else ''

audience_hubs={
 'geopolitics/':{
  'category':'Geopolitics',
  'title':'Geopolitics & international affairs',
  'description':'Independent analysis of geopolitics, international relations, democracy, sovereignty and global power, with perspectives from the Global South.',
  'topics':['Foreign policy','Sovereignty','International law','Democracy','Governance','Sanctions','Rules-based order','Media narratives','Election interference'],
  'related_categories':['Law & Policy']
 },
 'economics/':{
  'category':'Economics',
  'title':'Economics & global political economy',
  'description':'Independent economic analysis of global trade, industrial policy, development, inequality, capital flows and the political economy of the Global South.',
  'topics':['Economic development','Industrial policy','Global inequality','Trade','Free trade','Subsidies','Currency manipulation','Capital accumulation','Resource extraction','Stock markets','Economic growth'],
  'related_categories':['Capital Flows','Industries']
 }
}
for path,hub in audience_hubs.items():
 category=hub['category']
 items=[a for a in data if a['category']==category]
 relevant=[a for a in data if a['category'] in hub['related_categories'] and set(a['tags'].get('topics',[])) & set(hub['topics'])]
 hubbody=heading(hub['title'],hub['description'])
 hubbody+='<p>'+link('../','global-south/','Explore Global South analysis','more')+' · '+link('../','economics/' if category=='Geopolitics' else 'geopolitics/','Economics' if category=='Geopolitics' else 'Geopolitics','more')+'</p>'
 hubbody+=browse_topics(hub['topics'],'../')
 hubbody+='<section class="section audience-articles"><div class="heading"><h2>Latest '+E(category.lower())+' analysis</h2><span class="meta">'+str(len(items))+' articles</span></div><div class="tiles">'+''.join(card(a,'../') for a in items)+'</div></section>'
 if relevant: hubbody+=section('Related analysis',relevant,'../','archive/')
 page(path,hub['title'],hub['description'],hubbody)

# Primary Global South editorial section
gs_descriptions={
 'Latin America':'Independent Latin America and Caribbean analysis on geopolitics, sovereignty, economic development, trade and regional political institutions.',
 'Asia':'Independent analysis of Asian geopolitics, economies, trade, technology, industrial policy and sovereignty, including West Asia.',
 'Africa':'Independent analysis of African geopolitics, economic development, industrialization, resource extraction, trade and sovereignty.'
}
gs_pages=[gs_path()]+[gs_path(region) for region in REGIONS]
gs_hub_title='Global South'
gs_hub_desc='Independent Global South analysis: geopolitics, sovereignty, economic development, trade and global power across Latin America, Asia and Africa.'
page(gs_path(),'Global South affairs | Geopolitics and economics',gs_hub_desc,gs_intro(gs_hub_title,gs_hub_desc,'../',None)+gs_region_cards('../')+browse_topics(['Colonialism','Economic development','Sovereignty','International law','Sanctions','Industrial policy','Global inequality','Trade','Democracy'],'../')+''.join(series_preview(group,'../') for group in series_groups if all(a['globalSouth'] for a in group['parts']))+'<section class="section gs-articles"><div class="heading"><h2>All Global South analysis</h2><span class="meta">'+str(len(gs_matches()))+' articles</span></div><div class="tiles">'+''.join(gs_card(a,'../') for a in gs_matches())+'</div></section>')
for region in REGIONS:
 items=gs_matches(region)
 page(gs_path(region),region+' affairs | Global South',gs_descriptions[region],gs_intro(region,gs_descriptions[region],'../../',region)+'<section class="section gs-articles"><div class="heading"><h2>Latest '+E(region)+' analysis</h2><span class="meta">'+str(len(items))+' articles</span></div><div class="tiles">'+(''.join(gs_card(a,'../../') for a in items) if items else '<p>No published articles in this region yet.</p>')+'</div></section>','../../')

# homepage
lead=data[0];brief=data[3:8];capital=[a for a in data if a['category']=='Capital Flows' or set(taglist(a))&{'Currency manipulation','Payment systems','Stock markets','Capital allocation','Subsidies'}]
globalspot=[a for a in data if set(taglist(a))&{'Africa','Brazil','Ukraine','Iran'}]
topic_summary=''.join(f'<a class="topic" href="intelligence/#{k}"><strong>{E(v)}</strong><small>Browse related research</small></a>' for k,v in list(groups.items())[:3])
# No fake recent headlines: show most recent archive, date visibly.
home=f'''<div id="breaking-analysis" data-date="{iso(lead)}" class="section" hidden><strong>Breaking analysis</strong> · {link('',lead['page'],lead['title'],'more')}</div><div class="edition"><span>Latest edition · {day(lead)}</span><span>{len(data)} published analyses</span></div><section class="news" aria-label="Top stories"><div class="lead"><span class="kicker">Featured analysis · {E(lead['category'])}</span><h1>{link('',lead['page'],lead['title'])}</h1><p class="dek">{E(lead['description'])}</p><div class="meta">Eric Sarabia, Esq. · {day(lead)} · {lead['readMinutes']} min read</div><p>{link('',lead['page'],'Read the analysis →','more')}</p></div><div><span class="kicker">Latest analysis</span>{"".join(card(a) for a in data[1:3])}</div><aside class="brief"><h2 class="section-title">The briefing</h2>{"".join(card(a) for a in brief)}<p>{link('','archive/','Browse the archive →','more')}</p></aside></section>'''
home+=newsletter_panel(CONFIG,"home")
home+=gs_hub_preview()
home+='<section class="feature-band"><div><span class="kicker">Capital flows</span><h2>Follow the money.</h2><p>Explore investment, market incentives, ownership and the forces shaping economic power.</p>'+link('','capital/','Explore capital intelligence →','btn gold')+'<p><a class="more" href="dashboard/#flows">Open the capital-flow dashboard</a></p></div><div>'+''.join(card(a) for a in capital[:2])+'</div></section>'
home+=section('Global spotlight',globalspot[:3],more='intelligence/')
home+=''.join(series_preview(group,'',3) for group in series_groups)
home+='<section class="section"><div class="heading"><h2>Intelligence & research</h2>'+link('','intelligence/','All topics →','more')+'</div><div class="topic-grid">'+''.join(f'<a class="topic" href="{p}"><strong>{t}</strong><small>{d}</small></a>' for p,t,d in [('intelligence/','Country & industry intelligence','Browse tagged research'),('dashboard/','Global data monitor','Economic indicators and source links'),('research/','Ask Beyond Illusions','Search original published analysis'),('facts/','Facts vs. Narrative','Evidence and analytical methodology'),('reading/','Your reading list','Save articles and follow topics'),('podcast/','Beyond Illusions podcast','Publication and channel updates')] if p!='reading/' or READING_LIST_ENABLED)+'</div></section>'
home+=section('More from the archive',data[8:],more='archive/')
home+='<section class="section"><div class="panel"><span class="kicker">Our approach</span><h2>Facts. Context. Analysis.</h2><p>Define the issue, identify the governing rules, establish context and key players, examine evidence, and draw a conclusion.</p>'+link('','about/','Editorial methodology →','more')+'</div></section>'
if NEWSLETTER_ENABLED:
 page('newsletter/','Beyond Illusions newsletter','Subscribe to independent global affairs and economic analysis by Eric Sarabia, Esq.',heading('The Beyond Illusions newsletter','Independent perspectives on the forces shaping the world.')+newsletter_panel(CONFIG,'landing','../')+preferences_section(CONFIG,'../')+section('Latest analysis',data[:3],'../','archive/'))
output('newsletter.xml',newsletter_rss(data,SITE))
welcome=(ROOT/'content/newsletter-welcome.html').read_text(encoding='utf-8')
# Public design preview uses ordinary site URLs, never live subscriber-specific tokens.
welcome=welcome.replace('{{ manage_subscription_url }}', SITE+'newsletter/#newsletter-preferences').replace('{{ unsubscribe_url }}', SITE+'newsletter/')
output('newsletter/welcome-email.html','<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex"><title>Welcome email preview | Beyond Illusions</title></head><body style="margin:0;background:#f7f5ef"><div style="padding:12px;text-align:center;font:14px Arial,sans-serif;background:#e9e5da;color:#172534">Welcome email preview · Personal subscription links become active in delivered emails. <a href="./">Back to newsletter</a></div>'+welcome+'</body></html>')
output('index.html',shell('Global South affairs, geopolitics & economics','Beyond Illusions is an independent publication by Eric Sarabia, Esq. covering Global South affairs, geopolitics, economics, international law and global capital flows.','', '',home))
# topic-focused sections
page('capital/','Follow the money','Capital flows, investment incentives, market structures and global economic power.',heading('Follow the money','Trace capital, ownership and economic incentives behind global events.').replace('</section>','<p><a class="btn dark" href="../dashboard/#flows">Open capital-flow dashboard</a> &nbsp; <a class="more" href="../dashboard/#markets">Explore global markets</a></p></section>')+section('Capital flows & markets',capital,'../','archive/?category=Capital%20Flows')+'<section class="section"><h2 class="section-title">Research questions</h2><ul><li>Where is capital coming from, and where is it going?</li><li>Who controls assets and investment decisions?</li><li>What policy incentives and constraints shape markets?</li><li>What are the long-term economic implications?</li></ul></section>')
page('facts/','Facts vs. Narrative','The evidence-first methodology of Beyond Illusions.',heading('Facts vs. Narrative','Separate documented facts, claims, analysis and forecasts.')+'<section class="section"><div class="topic-grid">'+''.join(f'<div class="panel"><h3>{E(t)}</h3><p>{E(d)}</p></div>' for t,d in [('The claim','What has been asserted?'),('The evidence','What do primary sources establish?'),('Missing context','What relevant context is absent?'),('Economic interests','Who gains or loses?'),('Legal framework','Which rules and principles apply?'),('The assessment','What conclusions can the evidence support?')])+'</div></section>'+section('Explore published analyses',data[:6],'../','archive/'))
page('reading/','My reading list','Your saved articles and followed topics, stored on this device.',heading('My reading list','Saved articles and topic preferences stay on this browser; no account is required.')+'<section class="section"><h2>Saved articles</h2><div class="archive-list" id="saved-list"></div><h2>Followed topics</h2><div id="followed-list"></div><h2>Recently viewed</h2><div class="archive-list" id="recent-results"></div><h2>Reading recommendations</h2><div class="archive-list" id="personal-results"></div></section>')
# sources
sources=[('International Monetary Fund','https://www.imf.org/en/Data','Macroeconomics and financial stability'),('World Bank Open Data','https://data.worldbank.org/','Development, growth and trade'),('OECD Data Explorer','https://data-explorer.oecd.org/','Economic and industrial statistics'),('FRED','https://fred.stlouisfed.org/','Economic and financial time series'),('BIS Statistics','https://www.bis.org/statistics/','Banking and cross-border finance'),('WTO','https://www.wto.org/english/res_e/statis_e/statis_e.htm','International trade'),('UN Data','https://data.un.org/','International statistics'),('SEC EDGAR','https://www.sec.gov/edgar/search/','Corporate filings'),('International Court of Justice','https://www.icj-cij.org/','Cases and legal decisions'),('US Treasury','https://home.treasury.gov/','Fiscal policy and sanctions')]
resources=''.join(f'<div class="resource"><a href="{E(u)}">{E(n)} ↗</a><p>{E(d)}</p></div>' for n,u,d in sources)
page('research/','Research library','Search the full article archive and explore primary sources.',heading('Ask Beyond Illusions','Search the publication’s original articles using questions or keywords.')+'<section class="section"><form id="research-form"><label for="research-query"><strong>What would you like to understand?</strong></label><input class="query-input" type="search" id="research-query" placeholder="e.g. China subsidies, currency manipulation, free markets" required><button class="btn dark">Search the archive</button></form><p class="status">This is a source-linked archive search, not a generative AI answer. Results are excerpts from published articles.</p><div id="research-results" aria-live="polite"></div></section><section class="section"><h2 class="section-title">Primary-source research library</h2>'+resources+'</section>')
inds=[('NY.GDP.MKTP.CD','World GDP'),('FP.CPI.TOTL.ZG','Global inflation'),('NE.TRD.GNFS.ZS','Global trade')]
markets=[('S&P 500','https://fred.stlouisfed.org/series/SP500'),('Brent crude','https://fred.stlouisfed.org/series/DCOILBRENTEU'),('US 10-year Treasury','https://fred.stlouisfed.org/series/DGS10'),('Broad US dollar index','https://fred.stlouisfed.org/series/DTWEXBGS'),('Federal funds rate','https://fred.stlouisfed.org/series/FEDFUNDS')]
page('dashboard/','Global intelligence monitor','Official economic indicators and market-data sources.',heading('Global intelligence monitor','Latest available annual World Bank indicators, with official market source links.')+'<section class="section"><h2>Global economic indicators</h2><div class="indicators" id="indicator-grid">'+''.join(f'<div class="indicator" data-indicator="{c}"><span>{t}</span><strong>—</strong><p class="status">Loading latest available observation…</p><a class="more" href="https://data.worldbank.org/indicator/{c}">View source ↗</a></div>' for c,t in inds)+'</div><noscript>Enable JavaScript to request the latest observations, or open the indicator sources.</noscript></section><section class="section"><h2>Market monitor</h2><p>Open FRED for the latest available market observations; this website does not display unverified live prices.</p><div class="topic-grid">'+''.join(f'<a class="topic" href="{u}"><strong>{t}</strong><small>Official time series ↗</small></a>' for t,u in markets)+'</div></section>')
page('podcast/','Beyond Illusions podcast','Long-form conversations and economic analysis.',heading('Beyond Illusions podcast','Long-form analysis of economic, legal and geopolitical forces.')+'<section class="section"><p>Podcast channel links will appear here once the publication supplies its YouTube, Spotify or Apple Podcasts URLs.</p><a class="btn dark" href="https://beyondillusions.substack.com/">Follow publication updates →</a></section>')
page('about/','About & editorial standards','Beyond Illusions editorial methodology and publication transparency.',heading('About Beyond Illusions','Independent analysis by Eric Sarabia, Esq.')+'<section class="section columns"><div><h2>Our mission</h2><p>Navigate the noise and get to the heart of global issues through economics, law, history and capital flows. Eric Sarabia is an attorney with graduate training in economics and experience in investment and financial services.</p><h2>Analytical methodology</h2><ol><li>Identify the issue or question.</li><li>Identify the relevant rule, law or economic principle.</li><li>Establish historical context, facts and key players.</li><li>Analyze evidence and competing claims.</li><li>Draw conclusions and identify implications.</li></ol></div><div><h2>Editorial standards</h2><p>Differentiate fact, allegation, interpretation and opinion. Preserve original citations and identify the date of publication. Readers should evaluate the evidence and context of each article.</p><h2>Corrections and disclosures</h2><p>Readers can contact the publication via its Substack page to raise a factual correction or question. Any article-specific conflicts or financial interests should be disclosed alongside the relevant analysis. No blanket representation about conflicts is made here.</p><a class="btn dark" href="https://beyondillusions.substack.com/">Contact via Substack ↗</a></div></section>')
# Editorial series directory and individual series pages, in publication order.
series_dir_desc='Read Beyond Illusions editorial series from the first installment to the last.'
page('series/','Editorial series',series_dir_desc,heading('Editorial series',series_dir_desc)+''.join(series_preview(g,'../',3) for g in series_groups))
for group in series_groups:
 body=heading(group['name'],group['description'])+f'<section class="section series-installments"><div class="heading"><h2>Read in order</h2><span class="meta">{len(group["parts"])} of {group["total"]} installments</span></div><div class="tiles">'+''.join(series_part_card(a,'../../') for a in group['parts'])+'</div></section>'
 page(group['path'],group['name'],group['description'],body,'../../')
# Update only shared navigation and stylesheet version on independently maintained pages.
for name in STATIC_PAGES:
 p=ROOT/name
 original=p.read_text(encoding='utf-8')
 base='../'
 updated,n=re.subn(r'<body(?: class="([^"]*)")?>.*?</header>',lambda m:shared_header(base,m.group(1) or ''),original,count=1,flags=re.S)
 if n!=1:raise ValueError('Missing shared header on '+name)
 updated,n=re.subn(r'<nav class="nav" aria-label="Sections">.*?</nav>',lambda _:section_nav(base,name.removesuffix('index.html')),updated,count=1,flags=re.S)
 if n!=1:raise ValueError('Missing shared nav on '+name)
 updated=re.sub(r'premium\.css\?v=\d+', 'premium.css?v=10', updated)
 updated=update_static_head(updated,name.removesuffix('index.html'))
 if updated!=original:p.write_text(updated,encoding='utf-8')
paths=['','archive/','capital/','intelligence/','dashboard/','research/','reading/','facts/','about/','podcast/','series/']+(['newsletter/'] if NEWSLETTER_ENABLED else [])+list(audience_hubs)+[g['path'] for g in series_groups]+gs_pages+allpages+[a['page'] for a in data]
date_by_path={a['page']:parsedate_to_datetime(a['date']).date().isoformat() for a in data}
output('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+E(SITE+p)+'</loc>'+('<lastmod>'+date_by_path[p]+'</lastmod>' if p in date_by_path else '')+'</url>' for p in paths)+'</urlset>')
output('robots.txt','User-agent: *\nAllow: /\nSitemap: '+SITE+'sitemap.xml\n')
output('manifest.webmanifest',json.dumps({'name':'Beyond Illusions','short_name':'Beyond Illusions','start_url':'./','scope':'./','display':'standalone','background_color':'#081a2a','theme_color':'#081a2a','icons':[{'src':'assets/globe.svg','sizes':'any','type':'image/svg+xml','purpose':'any'}]}))
print(f'Built {len(data)} full articles, {len(allpages)} topic pages, {len(paths)} sitemap URLs.')
