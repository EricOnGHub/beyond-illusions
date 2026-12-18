from pathlib import Path
from lxml import html
from urllib.parse import urlsplit, unquote
import json
root=Path(__file__).resolve().parent.parent
posts=json.loads((root/'data/substack.json').read_text())
index=json.loads((root/'data/research.json').read_text())
assert len(posts)==len(index)
for p in index: assert (root/p).is_file()
for a in posts:
 d=html.parse(str(root/a['page']/'index.html'))
 assert len(d.xpath('//*[contains(@class,"article-text")]')[0].text_content().split())>100
 assert not d.xpath('//*[contains(@class,"article-text")]//img')
for p in root.rglob('index.html'):
 if '.git' in p.parts:continue
 d=html.parse(str(p))
 for h in d.xpath('//a/@href|//link/@href|//script/@src|//img/@src'):
  u=urlsplit(h)
  if u.scheme or u.netloc or not u.path:continue
  t=(p.parent/unquote(u.path)).resolve()
  if t.is_dir():t=t/'index.html'
  assert t.exists(),(p,h)
print(f'Validated {len(posts)} complete articles, search index and internal links.')
