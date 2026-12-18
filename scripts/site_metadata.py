"""Canonical publishing settings and public SEO metadata."""
from pathlib import Path
import json, html, re
from email.utils import parsedate_to_datetime
from urllib.parse import urlsplit
from lxml import html as lh

ROOT=Path(__file__).resolve().parents[1]
CONFIG=json.loads((ROOT/'config/site.json').read_text(encoding='utf-8'))
SITE=CONFIG['siteUrl'].rstrip('/')+'/'
assert urlsplit(SITE).scheme=='https' and urlsplit(SITE).netloc, 'Canonical site requires HTTPS'
NAME=CONFIG['publicationName']
LOGO=SITE+'assets/globe.svg'
SOCIAL=SITE+'assets/social-card.png'
ESC=lambda s:html.escape(str(s),quote=True)

def meta(name,value,prop=False):
    return f'<meta {"property" if prop else "name"}="{ESC(name)}" content="{ESC(value)}">'

def article_desc(article):
    subtitle=article['description'].strip()
    if len(subtitle)>=115: return subtitle
    # Add only existing author-approved prose, never invent metadata claims.
    for lead in article.get('passages',[])[:2]:
        if lead==subtitle or lead.startswith(subtitle): continue
        sentence=re.split(r'(?<=[.!?])\s+',lead,maxsplit=1)[0]
        if len(subtitle)+2+len(sentence)<=180 and len(sentence)>35:
            return subtitle.rstrip('.')+'. '+sentence
    return subtitle

def seo_head(title,desc,path,article=None):
    canonical=SITE+path
    summary=article_desc(article) if article else desc
    org={'@type':'NewsMediaOrganization','@id':SITE+'#publisher','name':NAME,'url':SITE,
         'logo':{'@type':'ImageObject','url':LOGO}}
    website={'@type':'WebSite','@id':SITE+'#website','url':SITE,'name':NAME,
             'publisher':{'@id':org['@id']},'inLanguage':'en'}
    page={'@type':'WebPage','@id':canonical+'#webpage','url':canonical,'name':title,
          'description':summary,'isPartOf':{'@id':website['@id']},'inLanguage':'en'}
    graph=[org,website,page]
    extras=''
    if article:
        author={'@type':'Person','@id':SITE+'about/#author','name':'Eric Sarabia','url':SITE+'about/'}
        published=parsedate_to_datetime(article['date']).isoformat()
        tags=list(dict.fromkeys(v for vs in article.get('tags',{}).values() for v in vs))
        entry={'@type':'Article','@id':canonical+'#article','url':canonical,'headline':article['title'],
               'description':summary,'datePublished':published,'author':{'@id':author['@id']},
               'publisher':{'@id':org['@id']},'mainEntityOfPage':{'@id':page['@id']},
               'articleSection':article['category'],'keywords':tags,'inLanguage':'en',
               'wordCount':len(article['searchText'].split()),'isAccessibleForFree':True}
        page['mainEntity']={'@id':entry['@id']};graph.extend([author,entry])
        extras=meta('article:published_time',published,True)+meta('article:section',article['category'],True)
        extras+=''.join(meta('article:tag',tag,True) for tag in tags)
    ld=json.dumps({'@context':'https://schema.org','@graph':graph},ensure_ascii=False).replace('<','\\u003c')
    # A site-wide brand share card, not a fabricated image of the reported event.
    return (f'<title>{ESC(title)} | {ESC(NAME)}</title>'+meta('description',summary)+
        f'<link rel="canonical" href="{ESC(canonical)}">'+meta('og:title',title,True)+
        meta('og:description',summary,True)+meta('og:url',canonical,True)+
        meta('og:type','article' if article else 'website',True)+meta('og:site_name',NAME,True)+
        meta('og:locale','en_US',True)+meta('og:image',SOCIAL,True)+meta('og:image:width','1200',True)+
        meta('og:image:height','630',True)+meta('og:image:alt','Beyond Illusions publication logo and name',True)+
        meta('twitter:card','summary_large_image')+meta('twitter:title',title)+
        meta('twitter:description',summary)+meta('twitter:image',SOCIAL)+
        meta('twitter:image:alt','Beyond Illusions publication logo and name')+extras+
        f'<script type="application/ld+json">{ld}</script>')

def update_static_head(document,path):
    """Replace only SEO metadata on independently maintained pages."""
    d=lh.fromstring(document)
    title=d.xpath('//title/text()')[0].removesuffix(' | '+NAME)
    desc=d.xpath('//meta[@name="description"]/@content')[0]
    head=re.search(r'<head>.*?</head>',document,re.S)
    if not head: raise ValueError('Missing head: '+path)
    old=head.group()
    # Remove only generated title/description/canonical/share/schema tags.
    new=re.sub(r'<title>.*?</title>|<meta\s+(?:name|property)="(?:description|og:[^"]+|twitter:[^"]+|article:[^"]+)"[^>]*>|<link\s+rel="canonical"[^>]*>|<script\s+type="application/ld\+json">.*?</script>','',old,flags=re.S)
    new=new.replace('</head>',seo_head(title,desc,path)+'</head>')
    return document[:head.start()]+new+document[head.end():]
