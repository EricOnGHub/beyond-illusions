from pathlib import Path
from lxml import html
from urllib.parse import urlsplit, unquote, urljoin
import json, hashlib, copy
from site_metadata import CONFIG, SITE, SOCIAL
from newsletter import username, CONTENT, panel, preferences_ready
from global_south import REGIONS, REGION_SLUGS, classify
from editorial_series import series_catalog
from lxml import etree
from generate_audio import narration, VERSION
from email.utils import parsedate_to_datetime
root=Path(__file__).resolve().parent.parent
posts=json.loads((root/'data/substack.json').read_text())
index=json.loads((root/'data/research.json').read_text())
assert len(posts)==len(index)>0
assert len({a['page'] for a in posts})==len(posts), 'Duplicate article URLs'
assert len({(a['title'].casefold(), a['description'].casefold()) for a in posts})==len(posts), 'Duplicate title and subtitle combinations'
assert [a['date'] for a in posts]==[a['date'] for a in sorted(posts,key=lambda a:parsedate_to_datetime(a['date']),reverse=True)], 'Manifest must be newest first'
records=[json.loads((root/p).read_text()) for p in index]
assert [x['page'] for x in records]==[a['page'] for a in posts], 'Search order differs from manifest'
lead=html.parse(str(root/'index.html')).xpath('//*[@class="lead"]//h1/a/@href')
assert lead==[posts[0]['page']], 'Homepage featured article is not latest'
for a in posts:
 if a.get('source')=='website':
  source=(root/a['sourceFile']).resolve()
  assert source.is_relative_to((root/'content').resolve()) and source.is_file(), ('Missing native source',a['title'])
  assert a['link']==SITE+a['page'], 'Website article URL mismatch'

article_audio_enabled=CONFIG.get('features',{}).get('articleAudio',True)
article_tags_enabled=CONFIG.get('features',{}).get('articleTags',True)
article_text_size_enabled=CONFIG.get('features',{}).get('articleTextSize',True)
# Every article not explicitly pending audio must have a valid portable narration matching its rendered text.
audio=json.loads((root/'audio/manifest.json').read_text())
assert set(audio)=={a['page'].strip('/').split('/')[-1] for a in posts if not a.get('audioPending')}, 'Narration index mismatch'
for a in posts:
 slug=a['page'].strip('/').split('/')[-1]
 doc=html.parse(str(root/a['page']/'index.html'))
 assert bool(doc.xpath('//article/div[@class="chips"]'))==article_tags_enabled, ('Article tag list visibility mismatch',slug)
 assert bool(doc.xpath('//*[@id="size-up"]'))==article_text_size_enabled, ('Article text-size visibility mismatch',slug)
 assert bool(doc.xpath('//*[@id="size-down"]'))==article_text_size_enabled, ('Article text-size visibility mismatch',slug)
 if not article_audio_enabled:
  assert not doc.xpath('//*[@id="listen" or @id="article-audio"]|//audio[@id="narration"]|//article/noscript//a[contains(@href,".mp3")]'), ('Article audio is disabled',slug)
 if a.get('audioPending'):
  assert a.get('audioPending') is True and a.get('source')=='website', ('Invalid audio pending flag',slug)
  doc=html.parse(str(root/a['page']/'index.html'))
  assert not doc.xpath('//audio[@id="narration"]|//*[@id="listen"]'), ('Missing-audio controls must be hidden',slug)
  continue
 record=audio[slug]
 path=root/'audio'/f'{slug}.mp3'
 assert record['path']==f'audio/{slug}.mp3' and path.is_file(), ('Missing audio',slug)
 assert path.stat().st_size==record['bytes'] and record['durationSeconds']>10, ('Invalid audio file',slug)
 assert record['sourceHash']==hashlib.sha256((VERSION+'\n'+narration(a)).encode()).hexdigest(), ('Narration must be regenerated',slug)
 doc=html.parse(str(root/a['page']/'index.html'))
 assert doc.xpath('//audio[@id="narration"]/@src')==([f'../../audio/{slug}.mp3'] if article_audio_enabled else []), ('Player visibility mismatch',slug)
# Validate the primary Global South section, regional memberships, and discoverability.
# SITE is loaded from the canonical settings.
for a,record in zip(posts,records):
 normalized=classify(copy.deepcopy(a))
 assert normalized==a, ('Invalid Global South metadata',a['title'])
 assert record.get('globalSouth')==a['globalSouth'] and record.get('globalSouthRegions')==a['globalSouthRegions'], ('Regional search metadata mismatch',a['title'])
 if a['globalSouth']:
  d=html.parse(str(root/a['page']/'index.html'))
  assert d.xpath('//nav[@aria-label="Article section"]/a[@class="gs-context-parent"]/@href')==['../../global-south/'], ('Missing section link',a['title'])
hub='global-south/'
regional_paths=[hub]+[hub+REGION_SLUGS[r]+'/' for r in REGIONS]
for path,region in zip(regional_paths,(None,*REGIONS)):
 d=html.parse(str(root/path/'index.html'))
 hrefs=d.xpath('//section[contains(concat(" ",normalize-space(@class)," ")," gs-articles ")]//article/h3/a/@href')
 actual=[urljoin(SITE+path,h) for h in hrefs]
 expected=[SITE+a['page'] for a in posts if a['globalSouth'] and (region is None or region in a['globalSouthRegions'])]
 assert actual==expected, ('Regional listing mismatch',path)
 assert len(d.xpath('//nav[@aria-label="Global South regions"]/a'))==4, ('Missing region navigation',path)
sitemap=etree.parse(str(root/'sitemap.xml')).xpath('//*[local-name()="loc"]/text()')
assert all(SITE+p in sitemap for p in regional_paths), 'Section pages absent from sitemap'
# Core editorial hubs must expose every article in their category as crawlable links.
for hub,category in [('geopolitics/','Geopolitics'),('economics/','Economics')]:
 d=html.parse(str(root/hub/'index.html'))
 links=d.xpath('//section[contains(concat(" ",normalize-space(@class)," ")," audience-articles ")]//article/h3/a/@href')
 assert [urljoin(SITE+hub,x) for x in links]==[SITE+a['page'] for a in posts if a['category']==category], ('Editorial hub listing mismatch',hub)
 assert SITE+hub in sitemap, ('Editorial hub missing from sitemap',hub)

assert len(sitemap)==len(set(sitemap)), 'Duplicate sitemap URLs'
assert all(u.startswith(SITE) for u in sitemap), 'Stale sitemap origin'
assert (root/'robots.txt').read_text().count('Sitemap: '+SITE+'sitemap.xml')==1, 'Robots sitemap mismatch'
assert (root/'CNAME').read_text().strip()==urlsplit(SITE).hostname, 'CNAME mismatch'
assert (root/'assets/social-card.png').is_file(), 'Missing brand share image'

# Map coverage must match the current country taxonomy, and the directory remains available for all tags.
world=json.loads((root/'data/world-map.json').read_text())
countries=sorted({t for a in posts for t in a['tags'].get('countries',[])})
map_expected={t for f in world['countries'] for t in [next((v for v in [f['name'],*f.get('aliases',[])] if v in countries),None)] if t}
intel=html.parse(str(root/'intelligence/index.html'))
links=intel.xpath('//svg[contains(@class,"country-map")]//a[@data-country-tag]')
assert {a.get('data-country-tag') for a in links}==map_expected and len(links)==len(map_expected), 'Country coverage map mismatch'
for a in links:
 tag=a.get('data-country-tag')
 assert a.get('aria-label') and a.get('href').startswith('../intelligence/countries/'), ('Inaccessible map link',tag)
 assert (root/'intelligence'/a.get('href')/'index.html').resolve().is_file(), ('Broken country map link',tag)
assert {x.text_content() for x in intel.xpath('//details[contains(@class,"country-directory")]//a/strong')}==set(countries), 'Country directory mismatch'
# Reviewed country profile pages must retain the country article collection and sourced numerical data.
from country_profiles import PROFILE_DATA, SNAPSHOT, METRICS, HEADLINE, metric_entry
assert set(PROFILE_DATA).issubset(set(countries)), 'Unknown country profile tags'
assert set(SNAPSHOT['countries'])=={p['code'] for p in PROFILE_DATA.values()}, 'Country indicator cache mismatch'
assert set(SNAPSHOT['indicators'])==set(METRICS), 'Missing indicator series'
for tag,profile in PROFILE_DATA.items():
 map_link=next((a for a in links if a.get('data-country-tag')==tag),None)
 if map_link is None:
  map_link=next(a for a in intel.xpath('//details[contains(@class,"country-directory")]//a') if a.xpath('string(strong)')==tag)
 profile_path=(root/'intelligence'/map_link.get('href')/'index.html').resolve()
 page_doc=html.parse(str(profile_path))
 assert page_doc.xpath('//h1/text()')==[tag], ('Country profile title mismatch',tag)
 cards=page_doc.xpath('//a[contains(@class,"country-metric")]')
 assert len(cards)==len(HEADLINE), ('Headline indicators missing',tag)
 code=profile['code']; iso2=SNAPSHOT['countries'][code]['iso2']
 for a,metric in zip(cards,HEADLINE):
  label,value,year,unit,source=metric_entry(code,iso2,metric)
  assert a.xpath('string(strong)')==value and year in a.text_content() and a.get('href')==source, ('Profile indicator data mismatch',tag,metric)
 assert len(page_doc.xpath('//table[contains(@class,"profile-table") and not(contains(@class,"profile-history"))]//tbody/tr'))==len(METRICS)-len(HEADLINE), ('Missing profile indicators',tag)
 assert len(page_doc.xpath('//div[contains(@class,"profile-note") and not(contains(@class,"profile-notes"))]'))==3, ('Missing profile context',tag)
 related=page_doc.xpath('//*[@id="country-articles"]//article/h3/a/@href')
 assert related==['../../../'+a['page'] for a in posts if tag in a['tags'].get('countries',[])], ('Missing related country articles',tag)
# Every editorial series has a dedicated landing page and ordered reading controls.
catalog=series_catalog(posts)
assert SITE+'series/' in sitemap, 'Series directory missing from sitemap'
directory=html.parse(str(root/'series/index.html'))
for group in catalog:
 path=group['path'];parts=group['parts']
 assert SITE+path in sitemap, ('Series page missing from sitemap',path)
 assert '../'+path in directory.xpath('//a/@href'), ('Series directory link missing',path)
 doc=html.parse(str(root/path/'index.html'))
 cards=doc.xpath('//section[contains(concat(" ",normalize-space(@class)," ")," series-installments ")]//article/h3/a/@href')
 assert [urljoin(SITE+path,x) for x in cards]==[SITE+a['page'] for a in parts], ('Series installments out of order',path)
 for i,a in enumerate(parts):
  page=html.parse(str(root/a['page']/'index.html'))
  links=page.xpath('//nav[@aria-label="Series parts"]/a/@href')
  assert links==['../../'+p['page'] for p in parts], ('Article series navigation missing',a['title'])
  assert page.xpath('//nav[@aria-label="Series parts"]/a[@aria-current="page"]/@href')==['../../'+a['page']], ('Article active part mismatch',a['title'])
  previous=page.xpath('//a[@data-series-direction="previous"]/@href')
  following=page.xpath('//a[@data-series-direction="next"]/@href')
  assert previous==(['../../'+parts[i-1]['page']] if i else []), ('Previous series part mismatch',a['title'])
  assert following==(['../../'+parts[i+1]['page']] if i+1<len(parts) else []), ('Next series part mismatch',a['title'])

home=html.parse(str(root/'index.html'))
reading_enabled=CONFIG.get('features',{}).get('readingList',True)
newsletter_enabled=CONFIG.get('features',{}).get('newsletter',True)
assert bool(home.xpath('//main//a[@href="reading/"]'))==reading_enabled, 'Reading-list promotion visibility mismatch'
assert bool(home.xpath('//main//section[contains(@class,"newsletter-panel")]'))==newsletter_enabled, 'Newsletter promotion visibility mismatch'
assert (root/'reading/index.html').is_file(), 'Reading-list route must be retained'
assert 'body.reading-list-disabled [data-save],body.reading-list-disabled [data-follow]{display:none!important}' in (root/'premium.css').read_text(), 'Missing reader feature visibility styles'
assert home.xpath('//*[@id="global-south"]//a[@class="gs-region-link"]/@href')==regional_paths[1:], 'Missing homepage regions'
for p in index: assert (root/p).is_file()
for a in posts:
 d=html.parse(str(root/a['page']/'index.html'))
 assert d.xpath('//h1/text()')==[a['title']], (a['title'],'Page title mismatch')
 assert len(d.xpath('//*[contains(@class,"article-text")]')[0].text_content().split())>100
 assert not d.xpath('//*[contains(@class,"article-text")]//img')
for p in root.rglob('index.html'):
 if '.git' in p.parts:continue
 d=html.parse(str(p))
 rel=p.relative_to(root).as_posix().removesuffix('index.html')
 canonical=SITE+rel
 assert d.xpath('//link[@rel="canonical"]/@href')==[canonical], ('Canonical URL mismatch',p)
 assert d.xpath('//meta[@property="og:url"]/@content')==[canonical], ('Social URL mismatch',p)
 assert d.xpath('//meta[@property="og:image"]/@content')==[SOCIAL], ('Social image mismatch',p)
 assert len(d.xpath('/html/head/title/text()'))==1 and len(d.xpath('//meta[@name="description"]/@content'))==1, ('Missing or duplicate metadata',p)
 assert d.xpath('//meta[@name="viewport"]'), ('Missing mobile viewport',p)
 assert canonical in sitemap, ('Page missing from sitemap',p)
 schema=json.loads(d.xpath('//script[@type="application/ld+json"]/text()')[0])['@graph']
 assert any(x.get('@type')=='WebPage' and x.get('url')==canonical for x in schema), ('WebPage schema mismatch',p)
 if rel.startswith('articles/'):
  post=next(a for a in posts if a['page']==rel)
  article=next(x for x in schema if x.get('@type')=='Article')
  assert article['url']==canonical and article['headline']==post['title'] and article['datePublished']==parsedate_to_datetime(post['date']).isoformat(), ('Article schema mismatch',p)
 utility=d.xpath('//div[contains(concat(" ",normalize-space(@class)," ")," utility ")]//a')
 assert any(a.text_content()=='My reading list' for a in utility)==reading_enabled, ('Reading-list header visibility mismatch',p)
 assert any(a.text_content()=='Subscribe to our newsletter' and 'newsletter-cta' in a.get('class','').split() for a in utility)==newsletter_enabled, ('Newsletter header visibility mismatch',p)
 assert bool(d.xpath('//header//a[contains(@class,"newsletter-subscribe")]'))==newsletter_enabled, ('Subscribe control visibility mismatch',p)
 assert ('reading-list-disabled' in (d.xpath('//body/@class') or [''])[0].split())== (not reading_enabled), ('Reading list control visibility mismatch',p)
 assert len(d.xpath('//header//button[@id="search-toggle"]'))==1, ('Search header control missing',p)
 nav=d.xpath('//nav[@class="nav"]//a')
 assert len(nav)>1 and nav[1].text_content()=='Global South' and nav[1].get('href','').endswith('global-south/'), ('Global South primary navigation missing',p)
 assert all(any(a.text_content()==label and a.get('href','').endswith(hub) for a in nav) for label,hub in [('Geopolitics','geopolitics/'),('Economics','economics/')]), ('Editorial hub navigation missing',p)
 assert any(a.text_content()=='Series' and a.get('href','').endswith('series/') for a in nav), ('Series directory navigation missing',p)
 for h in d.xpath('//a/@href|//link/@href|//script/@src|//img/@src|//audio/@src'):
  u=urlsplit(h)
  if u.scheme or u.netloc or not u.path:continue
  t=(p.parent/unquote(u.path)).resolve()
  if t.is_dir():t=t/'index.html'
  assert t.exists(),(p,h)
feed=etree.parse(str(root/'newsletter.xml'))
items=feed.xpath('/rss/channel/item')
assert len(items)==min(30,len(posts))
assert [x.findtext('guid') for x in items]==[SITE+a['page'] for a in posts[:30]], 'Newsletter feed differs from published archive'
for item in items:
 assert item.findtext('link')==item.findtext('guid')
 excerpt=html.fragment_fromstring(item.findtext('description'),create_parent='div')
 assert 0<len(excerpt.text_content().split())<=115 and not excerpt.xpath('.//h1|.//a'), 'Digest excerpt must be concise and unbranded'
 body=html.fragment_fromstring(item.findtext('{'+CONTENT+'}encoded'),create_parent='div')
 assert body.xpath('.//a[@href=$url]',url=item.findtext('link')), 'Missing article link in newsletter'
 assert 'By Eric Sarabia, Esq.' in body.text_content()
if newsletter_enabled:
 handle=username(CONFIG)
 for path in ['index.html','newsletter/index.html']+[a['page']+'index.html' for a in posts]:
  d=html.parse(str(root/path))
  assert d.xpath('//section[contains(@class,"newsletter-panel")]'), ('Missing newsletter panel',path)
  forms=d.xpath('//form[contains(@class,"newsletter-form")]')
  assert bool(forms)==bool(handle), ('Newsletter readiness mismatch',path)
  if handle:
   assert forms[0].get('action')=='https://buttondown.com/api/emails/embed-subscribe/'+handle
   assert forms[0].xpath('.//input[@type="email"][@name="email"][@required]')
# Verify the subscriber-preference contract and the welcome-email preview.
if newsletter_enabled:
 prefs=CONFIG['newsletter']['preferences']
 for key, options in prefs.items():
  assert key in {'topics','regions'} and len(options)>0
  assert len({v for v,label in options})==len(options), ('Duplicate preference values',key)
 landing=html.parse(str(root/'newsletter/index.html'))
 assert len(landing.xpath('//*[@id="newsletter-preferences"]'))==1
 assert landing.xpath('//a[@href="../newsletter/welcome-email.html"]')
 assert bool(landing.xpath('//input[starts-with(@name,"metadata__")]'))==preferences_ready(CONFIG)
 # Exercise configured signup without sending any data to a third party.
 test=copy.deepcopy(CONFIG)
 test['newsletter']['buttondownUsername']='example-test'
 test['newsletter']['preferencesEnabled']=True
 form=html.fragment_fromstring(panel(test,'landing'),create_parent='div')
 assert form.xpath('//form/@action')==['https://buttondown.com/api/emails/embed-subscribe/example-test']
 for key,options in prefs.items():
  assert form.xpath('//input[@type="checkbox" and @name=$name]/@value',name='metadata__'+key)==[v for v,label in options]
  assert not form.xpath('//input[@name=$name][@required]',name='metadata__'+key), 'Preferences must be optional'
 template=(root/'content/newsletter-welcome.html').read_text()
 assert '{{ manage_subscription_url }}' in template and '{{ unsubscribe_url }}' in template
 preview=(root/'newsletter/welcome-email.html').read_text()
 assert '{{' not in preview and 'Welcome email preview' in preview and 'Eric Sarabia, Esq.' in preview
print(f'Validated {len(posts)} complete articles, narration files, Global South regional sections, editorial series, search index and internal links.')
