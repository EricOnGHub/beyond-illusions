"""Generate crawlable article pages from explicitly approved public text in data/substack.json."""
import json, re, html, hashlib
from pathlib import Path
from xml.etree.ElementTree import Element, SubElement, tostring
ROOT=Path(__file__).resolve().parents[1]
BASE="https://ericonghub.github.io/beyond-illusions/"
DATA=ROOT/"data/substack.json"
posts=json.loads(DATA.read_text())
esc=lambda x:html.escape(str(x or ""),quote=True)
urls=[BASE]
for p in posts:
    if not p.get("link") or not p.get("title"): continue
    slug=re.sub(r"[^a-z0-9]+","-",p["title"].lower()).strip("-")[:75]+"-"+hashlib.sha256(p["link"].encode()).hexdigest()[:10]
    page="articles/"+slug+"/"
    p["page"]=page
    dest=ROOT/page
    dest.mkdir(parents=True,exist_ok=True)
    url=BASE+page
    title=esc(p["title"])
    desc=esc(p.get("description",""))
    # Only owner-approved public full text, never infer access from RSS content.
    full=p.get("public_full_text") if p.get("public_full_text_approved") is True else ""
    body="".join("<p>"+esc(t)+"</p>" for t in str(full or "").split("\n\n") if t.strip())
    if not body: body="<p>"+desc+"</p><p>Read the original article on Substack.</p>"
    canonical=url if full else p["link"]
    schema=json.dumps({"@context":"https://schema.org","@type":"Article","headline":p["title"],"description":p.get("description",""),"mainEntityOfPage":url,"publisher":{"@type":"Organization","name":"Beyond Illusions"}},ensure_ascii=False).replace("<","\\u003c")
    source=esc(p["link"])
    (dest/"index.html").write_text(f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title} | Beyond Illusions</title><meta name="description" content="{desc}"><link rel="canonical" href="{esc(canonical)}"><meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:type" content="article"><script type="application/ld+json">{schema}</script><link rel="stylesheet" href="../../styles.css"></head><body><header class="masthead"><div class="masthead-inner"><a class="brand" href="../../"><img class="brand-globe" src="../../assets/globe.svg" alt=""><span class="brand-name">BEYOND ILLUSIONS</span></a></div></header><main class="container article-layout"><a class="back-link" href="../../">← Back to newspaper</a><article><div class="article-eyebrow">{esc(p.get("category","Analysis"))}</div><h1>{title}</h1><p class="dek">{desc}</p><p>{esc(p.get("date",""))}</p>{body}<p><a class="text-link" href="{source}">Original publication on Substack ↗</a></p></article></main></body></html>""",encoding="utf-8")
    if full: urls.append(url)
DATA.write_text(json.dumps(posts,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
root=Element("urlset",xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
for url in urls: SubElement(SubElement(root,"url"),"loc").text=url
(ROOT/"sitemap.xml").write_bytes(tostring(root,encoding="utf-8",xml_declaration=True))
