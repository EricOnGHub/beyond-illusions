# Beyond Illusions

Independent digital newspaper by Eric Sarabia, Esq., hosted on [gobeyondillusions.com](https://gobeyondillusions.com/) on GitHub Pages.

## Publish directly from chat (preferred)

The Beyond Illusions chat is the editorial intake. Submit the final article title, subtitle, and body here and request publication. The publishing workflow is documented in [content/README.md](content/README.md). No Substack export, manual website editing, or RSS synchronization is required for website-native articles.

```sh
python -m pip install lxml
# Install FFmpeg with the flite filter and ffprobe for offline narration.
python scripts/publish_article.py --metadata /tmp/article.json --body /tmp/article.html
python scripts/validate_newspaper.py
```

Review the changed files, commit approved public content to `main`, and confirm the GitHub Pages deployment. The most recent publication date determines the homepage lead and archive order. Do not push test articles or drafts.

## Repository structure

| Path | Responsibility |
|---|---|
| `content/` | Approved website-native article bodies and publishing guide |
| `data/substack.json` | Authoritative manifest of all approved articles (legacy filename retained for compatibility) |
| `articles/<slug>/index.html` | Generated full article pages and stable share URLs |
| `global-south/` | Primary section and regional pages: Latin America, Asia, Africa |
| `series/` | Editorial series directory and each series in reading order |
| `scripts/editorial_series.py` | Series metadata, part ordering and duplicate validation |
| `scripts/global_south.py` | Shared editorial classification and region validation |
| `data/research.json`, `data/research/` | Generated full-text search index and records |
| `index.html`, `archive/`, `intelligence/`, `facts/`, `series/`, `sitemap.xml` | Generated editorial navigation and discovery |
| `dashboard/` | Independently maintained market intelligence dashboard |
| `audio/` | Public MP3 narration and audio manifest |
| `scripts/publish_article.py` | Register one native article, rebuild and generate its narration |
| `scripts/generate_audio.py` | Generate or refresh article MP3s locally, without an external service |
| `scripts/build_newspaper.py` | Regenerate editorial pages from approved manifest and preserved content |
| `scripts/validate_newspaper.py` | Check articles, narration source hashes, search and internal links |
| `.github/workflows/validate.yml` | Automatic validation on pushes and pull requests |

## Primary editorial section: Global South

Global South is the leading navigation section after Home. Its regional subsections are Latin America, Asia (including West Asia), and Africa. The homepage shows this section directly after the latest edition. The original categories (Geopolitics, Economics, etc.) remain available.

For new submissions, specify `"globalSouth": true` and `"globalSouthRegions": ["Latin America", "Asia", "Africa"]` using only the regions substantially covered. Specify `false` and an empty list for unrelated articles. A truly cross-regional or conceptual article can be included in the main Global South hub without a specific region. Multi-region articles appear once on the hub and once per relevant region, and retain their original URL and topical category. Classification is editorial, not a claim that every country in a continent is a member of the Global South.

## Editorial series

For a series submission, add `series` (common title), `seriesPart` (positive integer), optional `seriesTotal` (planned installments), and optional `seriesDescription` (shared summary) to the metadata of each article. The renderer creates a series landing page, directory, ordered article navigation, previous/next links, homepage preview, sitemap and relevant Global South series feature. The existing series URL is preserved.

## Rebuild or import

Run `python scripts/build_newspaper.py` and then `python scripts/generate_audio.py` for normal editorial rebuilds, including corrections to website-native article sources. Existing approved Substack articles reuse their preserved on-site full text.

To import **new** previously published Substack articles, add only specifically approved public entries to the manifest, then run `python scripts/build_newspaper.py /private/path/to/export.zip`. The importer refuses unmatched or non-public posts. Never upload a private export ZIP or subscriber CSV to the public repository. The retired RSS importer and legacy `build_articles.py` are not part of the publishing process and must not be run against this manifest.

The Listen button plays a hosted English MP3 using standard browser audio controls. A free, offline, computer-generated Flite voice is used; it needs no account, key or subscription. FFmpeg with the flite filter and ffprobe are required only when producing or updating audio files. A device-voice option is available as a fallback.

The site has browser-local reading controls, saved articles, followed topics, recently viewed and dark mode. The source-linked search retrieves published text, not AI-generated answers. The market dashboard is maintained separately from editorial publication.

## Canonical domain and SEO

`config/site.json` defines the canonical HTTPS site URL. The GitHub Pages `CNAME` retains the root domain; preserve all article paths and original Substack source links. The publisher and renderer use the same canonical setting, including structured data, share metadata, sitemap and robots.txt. The publication-wide social share card is branding only, not an article illustration. Verify Search Console ownership using the account-specific Google instructions; never invent a verification token.

## Editorial audience and discovery

Focus organic discovery on readers interested in Global South affairs, geopolitics and economics. Permanent landing pages at /global-south/, /geopolitics/ and /economics/ are regenerated from the approved manifest. Use relevant topics, country tags, and regional metadata; keep descriptive titles and subtitles that clearly identify the issue or place. Link readers to relevant published analysis, and keep factual claims sourced. Do not create empty keyword pages or duplicate articles. Search Console provides actual impressions, clicks and queries; use that evidence to evaluate editorial discovery rather than claiming search volume or rankings before data exists.

### Optional reader features

The public My reading list and Newsletter links/promotions are controlled by `features.readingList` and `features.newsletter` in `config/site.json`. Both are currently disabled. Reading-list save/follow controls are also hidden while its flag is off. Existing local reading-list data, the direct reading-list page, and the newsletter destination are retained. To restore either feature, set the corresponding flag to `true`, rebuild with `python scripts/build_newspaper.py`, validate, and publish.

## Country intelligence profiles

The Intelligence map links to the country pages generated from article country tags. Reviewed profile context is in `data/country-profiles.json`; the dated annual indicator cache is in `data/country-indicators.json` (World Bank WDI). Missing indicator values remain missing; the individual source links identify observations, units and years. To fetch a fresh snapshot and regenerate profiles, run `python scripts/refresh_country_indicators.py`, then `python scripts/build_newspaper.py` and `python scripts/validate_newspaper.py`. Review the data and editorial notes before committing. A normal article build uses the existing cache and does not require an external API call.
