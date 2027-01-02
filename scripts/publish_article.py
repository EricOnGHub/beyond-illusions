"""Register a single author-approved website-native article and regenerate editorial pages.

Usage:
  python scripts/publish_article.py --metadata /path/article.json --body /path/article.html

See content/README.md for the input schema and post-publication checklist.
This command changes local files only; review and commit before pushing.
"""
import argparse
from datetime import date, datetime, time, timezone
from email.utils import format_datetime
import html
import json
import re
from pathlib import Path
import subprocess
import sys
from urllib.parse import urlsplit
from lxml import html as lh
from global_south import classify
from editorial_series import series_catalog

ROOT = Path(__file__).resolve().parents[1]
from site_metadata import SITE as BASE
MANIFEST = ROOT / "data/substack.json"
TAG_GROUPS = ("countries", "regions", "topics", "industries", "keyPlayers")
CATEGORIES = ("Geopolitics", "Economics", "Capital Flows", "Industries", "Law & Policy")
ALLOWED = {"p", "h2", "h3", "h4", "strong", "b", "i", "em", "u", "s", "del", "blockquote", "ul", "ol", "li", "a", "br", "hr", "table", "thead", "tbody", "tr", "th", "td", "sup", "sub", "code", "pre", "figure", "figcaption"}

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--metadata", required=True, type=Path)
    ap.add_argument("--body", required=True, type=Path)
    ap.add_argument("--text-only", action="store_true", help="Publish without a pre-rendered audio track")
    args = ap.parse_args()

    m = json.loads(args.metadata.read_text(encoding="utf-8"))
    title = m["title"].strip()
    subtitle = m["subtitle"].strip()
    if not title or not subtitle:
        raise ValueError("Title and subtitle are required")
    category = m["category"]
    if category not in CATEGORIES:
        raise ValueError("Unsupported category")
    publication_date = date.fromisoformat(m["date"])
    slug = m.get("slug") or re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
        raise ValueError("Invalid article slug")
    tags = m["tags"]
    if set(tags) != set(TAG_GROUPS):
        raise ValueError("Provide all five tag groups; empty lists are allowed")
    for group in TAG_GROUPS:
        values = tags[group]
        if not isinstance(values, list) or any(not isinstance(v, str) or not v.strip() for v in values):
            raise ValueError(f"Invalid tag list: {group}")
        tags[group] = list(dict.fromkeys(v.strip() for v in values))

    body = args.body.read_text(encoding="utf-8")
    parsed = lh.fragment_fromstring(body, create_parent="div")
    if len(parsed.text_content().split()) < 100:
        raise ValueError("Article must include complete body text")
    for n in parsed.iterdescendants():
        if not isinstance(n.tag, str) or n.tag not in ALLOWED:
            raise ValueError(f"Unsupported article element: {n.tag}")
        allowed_attrs = {"href"} if n.tag == "a" else {"rowspan", "colspan"} if n.tag in {"td", "th"} else set()
        if set(n.attrib) - allowed_attrs:
            raise ValueError(f"Unsupported attribute on {n.tag}")
        if n.tag == "a" and urlsplit(n.get("href", "")).scheme not in {"http", "https"}:
            raise ValueError("Source links must be absolute HTTP(S) URLs")

    entries = json.loads(MANIFEST.read_text(encoding="utf-8"))
    page = f"articles/{slug}/"
    source = f"content/{slug}.html"
    if any(a["page"] == page or (a["title"].casefold() == title.casefold() and a["description"].casefold() == subtitle.casefold()) for a in entries) or (ROOT/source).exists():
        raise ValueError("Article already exists; use editorial correction workflow, not a duplicate")
    if (ROOT/page/"index.html").exists():
        raise ValueError("Article path already exists")
    record = {
        "title": title, "description": subtitle, "date": format_datetime(datetime.combine(publication_date, time(12), timezone.utc), usegmt=True),
        "category": category, "link": BASE + page, "guid": BASE + page,
        "page": page, "source": "website", "sourceFile": source, "tags": tags
    }
    if args.text_only:
        record["audioPending"] = True
    if "globalSouth" in m:
        record["globalSouth"] = m["globalSouth"]
    if "globalSouthRegions" in m:
        record["globalSouthRegions"] = m["globalSouthRegions"]
    classify(record)
    for key in ("series", "seriesPart", "seriesTotal", "seriesDescription"):
        if key in m:
            record[key] = m[key]
    series_catalog([record] + entries)
    (ROOT/source).parent.mkdir(parents=True, exist_ok=True)
    (ROOT/source).write_text(body.strip() + "\n", encoding="utf-8")
    MANIFEST.write_text(json.dumps([record] + entries, ensure_ascii=False, indent=2), encoding="utf-8")
    subprocess.run([sys.executable, str(ROOT/"scripts/build_newspaper.py")], cwd=ROOT, check=True)
    if not args.text_only:
        subprocess.run([sys.executable, str(ROOT/"scripts/generate_audio.py"), "--slug", slug], cwd=ROOT, check=True)
    print(f"Prepared {BASE + page}. Review output, then run scripts/validate_newspaper.py before committing.")

if __name__ == "__main__":
    main()
