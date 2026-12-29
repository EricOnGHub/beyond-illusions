# Beyond Illusions newsletter (Buttondown)

The site generates a branded article feed at https://gobeyondillusions.com/newsletter.xml whenever approved articles are published or the newspaper is rebuilt. It includes the latest 30 published articles, stable canonical GUIDs, publication dates, the author byline, full text for short articles, and introductory paragraphs plus a Read More link for long articles. Draft source files do not enter the feed.

## Activation (requires publication owner's Buttondown account)

1. Create or sign in to Buttondown. Set the newsletter name and author to Beyond Illusions; confirm the sender and any required mailing address. Use confirmed opt-in and keep the provider's unsubscribe link enabled.
2. Copy the real newsletter username from the account. Set `newsletter.buttondownUsername` in `config/site.json` (no password or API key). The homepage, articles and newsletter landing page then submit email addresses directly to the account's official Buttondown endpoint, without saving addresses to this repository. Rebuild and validate the site.
3. In Buttondown's Feeds settings, create an RSS automation pointing at https://gobeyondillusions.com/newsletter.xml. Select automatic delivery per new feed item, not a daily or weekly digest. The RSS automation is available on Buttondown's Basic plan; check pricing before authorizing payment.
4. Confirm the provider is configured to start with subsequent items, not send the existing archive. Preview the latest article as a draft or send a test to the owner's address; check the headline, byline, excerpt, Read More link, sender, and unsubscribe link. The feed includes inline navy, cream and gold editorial styling; if the provider strips inline styles, configure the equivalent colors in its Email design settings.
5. Verify registration and double opt-in with an authorized test address, then activate the automation. A published new article should appear once, using its canonical URL as a stable ID; test a rebuild to confirm no duplicate message.
6. If moving subscribers from Substack, import only the existing authorized list with their subscription preferences intact; do not re-add unsubscribed readers.

The account's username is public; do not commit API keys, subscriber CSVs or other credentials. Until the username is configured, the website explicitly shows a registration-pending notice instead of an inactive email field. Until the provider's RSS automation is activated and tested, delivery is not live.

Provider documentation:
- https://docs.buttondown.com/building-your-subscriber-base
- https://docs.buttondown.com/rss-to-email
- https://docs.buttondown.com/configuration-and-branding
