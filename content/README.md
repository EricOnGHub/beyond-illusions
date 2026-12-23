# Article publishing

Website-native articles are the public, author-approved text supplied to Beyond Illusions. Keep one HTML body per article in this directory. The byline, title, subtitle, publication date, reading time, table of contents, and editorial tags are rendered from metadata; do not duplicate them in the HTML body.

To publish a new article from the Beyond Illusions chat:

1. Use the submitted article text as the approved source. Flag substantive edits for review and do not invent citations, dates, or externally published versions.
2. Prepare a temporary HTML fragment made of paragraphs, headings (`h2` and `h3`), quotations, and source links. Prepare temporary metadata JSON:

```json
{
  "title": "Article title",
  "subtitle": "Article subtitle",
  "date": "2026-12-17",
  "category": "Law & Policy",
  "globalSouth": true,
  "globalSouthRegions": ["Latin America", "Asia"],
  "tags": {
    "countries": ["United States"],
    "regions": [],
    "topics": ["Media narratives"],
    "industries": ["Media"],
    "keyPlayers": []
  }
}
```

The available topical categories are Geopolitics, Economics, Capital Flows, Industries and Law & Policy. Global South is the primary editorial section, with Latin America, Asia and Africa as regional subsections. For every new article, make a deliberate editorial assignment: set `globalSouth` to true and select the substantively relevant `globalSouthRegions`, or set it to false with an empty list for unrelated topics. An article may belong to more than one region. Broad Global South analysis may have an empty regional list with `globalSouth: true`. The primary section and regional pages update during every build. Use existing tags where suitable; the build automatically creates pages for new tags. The publication date is interpreted as a calendar date. An optional unique lowercase hyphenated `slug` may be supplied.

3. From the latest `main` checkout run:

```sh
python -m pip install lxml
# FFmpeg with the flite filter and ffprobe must be installed.
python scripts/publish_article.py --metadata /tmp/article.json --body /tmp/article.html
python scripts/validate_newspaper.py
git diff --stat
```

The publishing command rejects duplicates and generates a permanent article page, homepage featured analysis, archive, full-text search, topic pages, related analysis, sitemap, and a locally generated English MP3 narration. It updates the site-wide article manifest automatically. It does not publish to Substack or change website hosting/access. When an article is being published before its narration is available, pass `--text-only` to mark its audio as pending and omit the Listen control. To add narration later, install the matching MP3 and its manifest record, remove `audioPending` from that article’s metadata, rebuild, and validate before publishing.

4. Inspect the new title, subtitle, byline (**By Eric Sarabia, Esq.**), article body, date, source links, and homepage position. Test Listen playback and verify that the MP3 is present. Review the diff for unintended changes and preserve independently maintained dashboard pages. Never commit private exports, subscriber data, credentials, draft notes, or temporary input files. Only commit the intended public files.

5. Commit and push to `main` in one atomic update. Confirm both the Validate website and GitHub Pages deployment workflows succeeded. Report the article URL and any editorial adjustments or verification limitations.

## Editorial series

Use the same `series` name for every installment, and specify a unique integer `seriesPart` (1, 2, 3, ...). Include `seriesTotal` when the final number of installments is known, plus an optional common `seriesDescription`. Keep the submitted article title/subtitle and byline; the site renders the series page, individual part links, previous/next controls and series directory automatically. For a complete series published on one date, keep its parts in reading order in the manifest. Validate and generate narration for all new installments before deploying.

## Corrections

For corrections to an existing native article, change its source HTML and manifest metadata in place, retain its URL, run `python scripts/build_newspaper.py` and `python scripts/generate_audio.py`, validate, and publish. Do not create a duplicate article. Imported articles retain their existing on-site bodies; a new Substack import requires a private export and explicit public approval.
