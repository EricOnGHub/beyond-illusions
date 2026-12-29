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

## Welcome email and subscriber interests

**Subject:** Welcome to Beyond Illusions — Look beyond the headlines

Use the body in `content/newsletter-welcome.html` in Buttondown's welcome email settings (Settings → Subscribing → Welcome). Send immediately after subscription confirmation, not before. Keep the personalized `{{ manage_subscription_url }}` and `{{ unsubscribe_url }}` variables intact; enable the Portal and confirm the email retains the required sender/footer details. Preview the actual email in Buttondown and send a test before activation. The public design preview is https://gobeyondillusions.com/newsletter/welcome-email.html; it does not contain actual subscriber tokens.

Configure two optional multi-select subscribe form inputs in Buttondown: `topics` and `regions`. The canonical labels and proposed option IDs are in `config/site.json` under `newsletter.preferences`. Confirm exact option IDs from Buttondown's generated embed form (replace the proposed IDs in configuration with provider-issued IDs if they differ). Enable the Portal so subscribers can edit choices securely using their personalized link. If desired, enable automatic tagging of the fields where supported.

Set `newsletter.preferencesEnabled` to true only after confirming the fields, option IDs and Portal are configured. Test the full form with multiple topics and regions, no preferences, and an existing subscriber changing preferences; check those values in Buttondown. The site posts selected options directly to Buttondown, without storing private data locally or supplying API credentials. Registration is disabled until a real account username is configured.

All approved article publications continue to go to the general audience by default. Preferences enable targeted editions or future segmentation; they do not presently suppress articles from the general feed. Before enabling targeted automatic delivery, confirm provider routing support or implement a single deduplicated dispatch per article that honors the selected options, subscriber consent, unsubscribe status and general-audience defaults. Do not configure multiple overlapping feed automations that send duplicate copies.

Custom welcome emails require the appropriate Buttondown plan, as do some segmentation features. Review current pricing before authorizing payment.

Provider documentation:
- https://docs.buttondown.com/transactional-emails-welcome
- https://docs.buttondown.com/portal
- https://docs.buttondown.com/building-your-subscriber-base
- https://docs.buttondown.com/segmenting-your-audience

Set `newsletter.deliveryEnabled` to true only when the real RSS delivery automation has been tested and enabled. Until then the public signup invites readers to register ahead of launch. The account handle is beyondillusions.
