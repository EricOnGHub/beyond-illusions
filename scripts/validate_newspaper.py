from pathlib import Path
from lxml import html
from urllib.parse import urlsplit, unquote
import json, hashlib
from generate_audio import narration, VERSION
from email.utils import parsedate_to_datetime
root=Path(__file__).resolve().parent.parent
posts=json.loads((root/'data/substack.json').read_text())
index=json.loads((root/'data/research.json').read_text())
assert len(posts)==len(index)>0
assert len({a['page'] for a in posts})==len(posts), 'Duplicate article URLs'
assert len({a['title'].casefold() for a in posts})==len(posts), 'Duplicate titles'
assert [a['date'] for a in posts]==[a['date'] for a in sorted(posts,key=lambda a:parsedate_to_datetime(a['date']),reverse=True)], 'Manifest must be newest first'
records=[json.loads((root/p).read_text()) for p in index]
assert [x['page'] for x in records]==[a['page'] for a in posts], 'Search order differs from manifest'
lead=html.parse(str(root/'index.html')).xpath('//*[@class="lead"]//h1/a/@href')
assert lead==[posts[0]['page']], 'Homepage featured article is not latest'
for a in posts:
 if a.get('source')=='website':
  source=(root/a['sourceFile']).resolve()
  assert source.is_relative_to((root/'content').resolve()) and source.is_file(), ('Missing native source',a['title'])
  assert a['link']=='https://ericonghub.github.io/beyond-illusions/'+a['page'], 'Website article URL mismatch'

# Every article must have a valid portable narration matching its rendered text.
audio=json.loads((root/'audio/manifest.json').read_text())
assert set(audio)=={a['page'].strip('/').split('/')[-1] for a in posts}, 'Narration index mismatch'
for a in posts:
 slug=a['page'].strip('/').split('/')[-1]
 record=audio[slug]
 path=root/'audio'/f'{slug}.mp3'
 assert record['path']==f'audio/{slug}.mp3' and path.is_file(), ('Missing audio',slug)
 assert path.stat().st_size==record['bytes'] and record['durationSeconds']>10, ('Invalid audio file',slug)
 assert record['sourceHash']==hashlib.sha256((VERSION+'\n'+narration(a)).encode()).hexdigest(), ('Narration must be regenerated',slug)
 doc=html.parse(str(root/a['page']/'index.html'))
 assert doc.xpath('//audio[@id="narration"]/@src')==[f'../../audio/{slug}.mp3'], ('Missing player',slug)
for p in index: assert (root/p).is_file()
for a in posts:
 d=html.parse(str(root/a['page']/'index.html'))
 assert d.xpath('//h1/text()')==[a['title']], (a['title'],'Page title mismatch')
 assert len(d.xpath('//*[contains(@class,"article-text")]')[0].text_content().split())>100
 assert not d.xpath('//*[contains(@class,"article-text")]//img')
for p in root.rglob('index.html'):
 if '.git' in p.parts:continue
 d=html.parse(str(p))
 for h in d.xpath('//a/@href|//link/@href|//script/@src|//img/@src|//audio/@src'):
  u=urlsplit(h)
  if u.scheme or u.netloc or not u.path:continue
  t=(p.parent/unquote(u.path)).resolve()
  if t.is_dir():t=t/'index.html'
  assert t.exists(),(p,h)
print(f'Validated {len(posts)} complete articles, narration files, search index and internal links.')
