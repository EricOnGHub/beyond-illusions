# Beyond Illusions
Text-first independent digital newspaper, hosted on GitHub Pages.

## Publishing (no RSS)
1. Export posts from Substack. Do not upload the export ZIP or subscriber CSV to the public repository.
2. Add only approved, public articles to `data/substack.json` (title exactly matches exported title; original link, date, category, local page path, and editorial tags). Entries must be approved for public publication. For a website-native article, store its approved HTML in `content/` and add metadata with `"source": "website"` and `"sourceFile": "content/filename.html"`; use the canonical website article URL rather than a Substack URL.
3. Install Python 3 and lxml (`python -m pip install lxml`).
4. Run `python scripts/build_newspaper.py /private/path/to/export.zip` from the repo. It refuses missing/non-public posts and renders articles, archive, topics, search data, series, homepage, and sitemap. It does not use RSS or copy subscriber data.
5. Review changes, commit and push to main. GitHub Pages publishes from that branch.

Article reading controls, saved articles, followed topics, recently viewed and dark mode use browser-local storage. The search assistant retrieves published text, not AI-generated answers. World Bank indicators request the latest available annual observation; FRED market links are provided without fabricated quotes. Podcast URLs, authentication, cross-device synchronization, licensed live market feeds, analytics-backed most-read ranking and a generative assistant require additional configuration/services.
