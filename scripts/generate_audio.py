"""Generate portable English MP3 narration for approved website articles (no API key).

Requires FFmpeg built with the flite filter, ffprobe, and lxml. Generate only
missing or changed narrations; the manifest tracks the source text hash.
"""
import argparse
import concurrent.futures
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unicodedata

from lxml import html

ROOT = Path(__file__).resolve().parents[1]
AUDIO = ROOT / "audio"
MANIFEST = AUDIO / "manifest.json"
VOICE = "slt"
VERSION = "flite-slt-24k-v1"
BLOCKS = {"p", "h2", "h3", "h4", "h5", "h6", "li", "blockquote", "figcaption", "td", "th"}

def normal_text(s):
    s = s.translate(str.maketrans({"“": '"', "”": '"', "‘": "'", "’": "'", "—": ". ", "–": "-", "…": "...", "×": " times ", "•": ". "}))
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode("ascii")

def narration(post):
    doc = html.parse(str(ROOT / post["page"] / "index.html"))
    article = doc.xpath('//*[contains(concat(" ",normalize-space(@class)," ")," article-text ")]')[0]
    paragraphs = []
    for node in article.iterdescendants():
        if node.tag not in BLOCKS:
            continue
        if any(parent.tag in BLOCKS for parent in node.iterancestors() if parent is not article):
            continue
        value = " ".join(node.text_content().split())
        if value:
            paragraphs.append(value)
    body = "\n\n".join(paragraphs) or " ".join(article.text_content().split())
    return normal_text(post["title"] + ".\n" + post["description"] + ".\nBy Eric Sarabia, Esquire.\n\n" + body)

def render(post, existing):
    slug = post["page"].strip("/").split("/")[-1]
    path = AUDIO / (slug + ".mp3")
    text = narration(post)
    digest = hashlib.sha256((VERSION + "\n" + text).encode()).hexdigest()
    previous = existing.get(slug, {})
    if path.is_file() and previous.get("sourceHash") == digest and path.stat().st_size == previous.get("bytes"):
        return slug, previous
    with tempfile.TemporaryDirectory(prefix="bi-audio-") as tmp:
        txt = Path(tmp) / "article.txt"
        txt.write_text(text, encoding="ascii")
        target = Path(tmp) / "narration.mp3"
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-f", "lavfi",
                        "-i", f"flite=textfile={txt}:voice={VOICE}",
                        "-ac", "1", "-ar", "24000", "-b:a", "24k", "-y", str(target)], check=True)
        duration = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                                  "-of", "default=noprint_wrappers=1:nokey=1", str(target)], text=True))
        if duration < 10 or target.stat().st_size < 5000:
            raise RuntimeError(f"Narration is incomplete: {slug}")
        shutil.copyfile(target, path)
    result = {"path": "audio/" + path.name, "sourceHash": digest, "durationSeconds": round(duration, 1),
              "bytes": path.stat().st_size, "engine": VERSION}
    print(f"{slug}: {duration:.0f}s, {path.stat().st_size:,} bytes", flush=True)
    return slug, result

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--slug", action="append", help="Only render specified article slug (repeat for multiple articles); default: all approved articles")
    ap.add_argument("--jobs", type=int, default=4)
    args = ap.parse_args()
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise SystemExit("Install FFmpeg with the flite filter and ffprobe; no paid service is required.")
    filters = subprocess.check_output(["ffmpeg", "-hide_banner", "-filters"], text=True)
    if " flite " not in filters:
        raise SystemExit("FFmpeg needs the flite text-to-speech filter.")
    AUDIO.mkdir(exist_ok=True)
    posts = json.loads((ROOT / "data/substack.json").read_text())
    existing = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    selected = [p for p in posts if not args.slug or p["page"].strip("/").split("/")[-1] in args.slug]
    if not selected:
        raise SystemExit("No matching approved article")
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, min(args.jobs, 8))) as pool:
        for slug, item in pool.map(lambda p: render(p, existing), selected):
            existing[slug] = item
    MANIFEST.write_text(json.dumps(existing, indent=2) + "\n")
    print(f"Verified {len(selected)} approved narration file(s).")

if __name__ == "__main__":
    main()
