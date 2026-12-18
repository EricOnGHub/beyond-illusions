# Beyond Illusions

Independent digital newspaper by Eric Sarabia, Esq., hosted on [GitHub Pages](https://ericonghub.github.io/beyond-illusions/).

## Publish directly from chat (preferred)

The Beyond Illusions chat is the editorial intake. Submit the final article title, subtitle, and body here and request publication. The publishing workflow is documented in [content/README.md](content/README.md). No Substack export, manual website editing, or RSS synchronization is required for website-native articles.

```sh
python -m pip install lxml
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
| `data/research.json`, `data/research/` | Generated full-text search index and records |
| `index.html`, `archive/`, `intelligence/`, `facts/`, `series/`, `sitemap.xml` | Generated editorial navigation and discovery |
| `dashboard/` | Independently maintained market intelligence dashboard |
| `scripts/publish_article.py` | Register one native article and rebuild |
| `scripts/build_newspaper.py` | Regenerate editorial pages from approved manifest and preserved content |
| `scripts/validate_newspaper.py` | Check completeness and internal links |
| `.github/workflows/validate.yml` | Automatic validation on pushes and pull requests |

## Rebuild or import

Run `python scripts/build_newspaper.py` for normal editorial rebuilds, including corrections to website-native article sources. Existing approved Substack articles reuse their preserved on-site full text.

To import **new** previously published Substack articles, add only specifically approved public entries to the manifest, then run `python scripts/build_newspaper.py /private/path/to/export.zip`. The importer refuses unmatched or non-public posts. Never upload a private export ZIP or subscriber CSV to the public repository. The retired RSS importer and legacy `build_articles.py` are not part of the publishing process and must not be run against this manifest.

The site has browser-local reading controls, saved articles, followed topics, recently viewed and dark mode. The source-linked search retrieves published text, not AI-generated answers. The market dashboard is maintained separately from editorial publication.
