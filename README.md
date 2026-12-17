# Beyond Illusions — digital newspaper

Independent commentary and analysis of world affairs, economics, markets, law and capital flows.

## Website

This repository contains the first version of the **Beyond Illusions** digital publication, designed for GitHub Pages. It is a dependency-free static site using HTML, CSS and vanilla JavaScript.

### Features

- Responsive editorial homepage using the Beyond Illusions navy-and-gold identity
- Section navigation, keyword search and topic filters
- Article views that distinguish *editorial concepts* from *published Substack articles*
- Dedicated capital-flows, editorial-methodology, newsletter and podcast sections
- Configurable YouTube, Spotify and Substack links
- Scheduled Substack RSS import to `data/substack.json` using GitHub Actions
- No invented live market ticker or invented published articles

### Connect your Substack

Edit `config/site.json` and add your real publication address:

```json
{
  "publicationName": "Beyond Illusions",
  "tagline": "Decoding the World—One Event at a Time",
  "substackUrl": "https://YOUR-PUBLICATION.substack.com",
  "youtubeUrl": "",
  "spotifyUrl": ""
}
```

After committing that edit, go to **Actions → Sync Substack articles → Run workflow**. The workflow also runs on a schedule. Imported posts show the article headline, excerpt, date and image and link to the original on Substack. The site does **not** expose paid article full text and does not collect subscriber emails. Subscribe buttons link to Substack.

Because the importer runs on GitHub Actions, visitors do not need a cross-origin RSS proxy.

### Publish with GitHub Pages

1. Open **Settings → Pages** in the repository.
2. Under **Build and deployment**, select **Deploy from a branch**.
3. Select **main**, **/(root)**, and **Save**.
4. Once Pages is active, the expected URL is `https://ericonghub.github.io/beyond-illusions/`.

GitHub Pages settings must be enabled by the repository owner. Merely committing code does not establish that the live site is deployed.

### Project files

- `index.html` — semantic newspaper page and article reader
- `styles.css` — responsive design and editorial brand system
- `app.js` — navigation, stories, filters and dynamic content
- `assets/globe.svg` — brand-compatible globe icon
- `config/site.json` — publication and channel configuration
- `data/substack.json` — imported posts
- `scripts/sync_substack.py` — RSS import and sanitization
- `.github/workflows/sync-substack.yml` — daily import automation

### Content policy

The initially displayed story headlines are labelled **Editorial Concept** and link to topic outlines, not to fabricated articles. Replace these concepts with original research when it is available. Headlines and excerpts imported from Substack are treated as published posts. Some illustrative photography loads from Unsplash; verify appropriate image licenses and replace with commissioned or licensed images before a formal launch.

### Next production steps

Supply the real Substack URL and podcast channel links, finalize the official high-resolution logo asset, add editorial/privacy/contact pages, test analytics/SEO, and configure a domain if desired.
