"""Prepare a branded, public RSS feed for Buttondown's RSS-to-email automation.
No subscriber information or credentials are stored in the repository.
"""
import html
import re
from email.utils import format_datetime, parsedate_to_datetime
from xml.etree import ElementTree as ET
from lxml import html as lh

CONTENT = 'http://purl.org/rss/1.0/modules/content/'
ATOM = 'http://www.w3.org/2005/Atom'
ET.register_namespace('content', CONTENT)
ET.register_namespace('atom', ATOM)
E = lambda s: html.escape(str(s), quote=True)


def username(config):
    value = config.get('newsletter', {}).get('buttondownUsername', '')
    if value and not re.fullmatch(r'[A-Za-z0-9_-]+', value):
        raise ValueError('Use the Buttondown newsletter username, not a URL or email address')
    return value


def preferences_ready(config):
    return bool(username(config) and config.get('newsletter', {}).get('preferencesEnabled'))


def preference_groups(config, interactive=False):
    """Use Buttondown's documented multi-select input format.
    The owner must first verify option IDs in the real provider embed snippet.
    """
    prefs = config['newsletter']['preferences']
    groups = []
    for key, title in [('topics', 'Preferred topics'), ('regions', 'Preferred regions')]:
        choices = prefs[key]
        if interactive:
            fields = ''.join(f'<label class="preference-option"><input type="checkbox" name="metadata__{E(key)}" value="{E(value)}"><span>{E(label)}</span></label>' for value, label in choices)
            groups.append(f'<fieldset class="preference-group"><legend>{title}</legend><div class="preference-options">{fields}</div></fieldset>')
        else:
            fields = ''.join(f'<li>{E(label)}</li>' for _, label in choices)
            groups.append(f'<div class="preference-group"><h3>{title}</h3><ul class="preference-options">{fields}</ul></div>')
    return '<div class="preference-grid">' + ''.join(groups) + '</div>'


def panel(config, location, base=''):
    """Only show a real form once the account-specific endpoint is configured."""
    if not config.get('features', {}).get('newsletter'):
        return ''
    handle = username(config)
    field_id = 'newsletter-email-' + location
    landing = location == 'landing'
    heading = 'Receive Beyond Illusions in your inbox'
    if handle:
        action = 'https://buttondown.com/api/emails/embed-subscribe/' + E(handle)
        description = ('A weekly digest of independent analysis on geopolitics, economics and global capital flows, delivered on Friday evenings.' if config['newsletter'].get('deliveryEnabled') else 'Sign up now to receive independent analysis of geopolitics, economics and global capital flows when newsletter delivery launches.')
        choices = ''
        if landing and preferences_ready(config):
            choices = '<p class="newsletter-note">Choose as many interests as you like, or leave them blank for general coverage. You can update them later.</p>' + preference_groups(config, True)
        controls = f'''<form action="{action}" method="post" class="newsletter-form">
<label for="{field_id}">Email address</label><div class="newsletter-fields"><input id="{field_id}" type="email" name="email" autocomplete="email" placeholder="you@example.com" required><input type="hidden" name="embed" value="1">{'<button class="btn gold" type="submit">Subscribe</button>' if not choices else ''}</div>{choices}{'<button class="btn gold" type="submit">Subscribe</button>' if choices else ''}
<p class="newsletter-note">By subscribing, you agree to receive Beyond Illusions emails. Unsubscribe at any time. <a href="https://buttondown.com/privacy">Email privacy</a>.</p></form>'''
        if not landing and preferences_ready(config):
            controls += f'<p class="newsletter-note"><a href="{base}newsletter/#newsletter-preferences">Choose your topics and regions</a></p>'
    else:
        description = 'Our email newsletter is being prepared. Subscription registration will open once the delivery service is connected.'
        controls = f'<p class="newsletter-note">In the meantime, <a href="{base}archive/">explore the published analysis</a> or <a href="{base}newsletter.xml">follow the RSS feed</a>.</p>'
        if not landing:
            controls += f'<p class="newsletter-note"><a href="{base}newsletter/#newsletter-preferences">Explore newsletter interests</a></p>'
    panel_class = 'newsletter-panel newsletter-panel-landing' if landing else 'newsletter-panel'
    section_id = ' id="newsletter-preferences"' if landing and preferences_ready(config) else ''
    return f'<section class="{panel_class}" aria-labelledby="newsletter-heading-{location}"{section_id}><div><span class="kicker">Beyond Illusions Newsletter</span><h2 id="newsletter-heading-{location}">{heading}</h2><p>{description}</p></div><div>{controls}</div></section>'


def preferences_section(config, base=''):
    ready = preferences_ready(config)
    if ready:
        choices = '<p>Use the subscription form above to select your interests. Already subscribed? Sign in securely to update them.</p><p><a class="btn dark" href="https://buttondown.com/login?subscriber=1">Manage my preferences</a></p>'
        section_id = 'newsletter-manage'
    else:
        choices = '<p>These optional preferences will be available when newsletter registration is activated. Readers will be able to select multiple interests or receive general coverage.</p>' + preference_groups(config)
        section_id = 'newsletter-preferences'
    return f'<section class="section newsletter-preferences" id="{section_id}"><h2 class="section-title">Make it your newsletter</h2>{choices}<p class="status">Your selections help us personalize future editions. You will continue to receive the weekly digest by default.</p><p><a class="more" href="{base}newsletter/welcome-email.html">Preview the welcome email →</a></p></section>'


def article_email(a, site):
    url = site + a['page']
    root = lh.fragment_fromstring(a['body'], create_parent='div')
    long = len(root.text_content().split()) > 450
    if long:
        parts = []
        count = 0
        for node in root.xpath('.//p'):
            value = ' '.join(node.text_content().split())
            if not value:
                continue
            words = len(value.split())
            if count + words > 350:
                if not parts:
                    parts.append('<p>' + E(' '.join(value.split()[:300])) + '…</p>')
                break
            parts.append('<p>' + E(value) + '</p>')
            count += words
            if count >= 260:
                break
        article = ''.join(parts) or '<p>' + E(a['description']) + '</p>'
    else:
        for node in root.xpath('.//*[@id]'):
            node.attrib.pop('id', None)
        article = (root.text or '') + ''.join(lh.tostring(n, encoding='unicode', method='html') for n in root)
    label = 'Read More' if long else 'Read on website'
    date = parsedate_to_datetime(a['date']).strftime('%B %d, %Y')
    return f'''<div style="max-width:620px;margin:0 auto;background:#fffefb;color:#172534;font-family:Georgia,serif;font-size:17px;line-height:1.65;">
<div style="background:#081a2a;color:#fffefb;padding:22px 20px;border-bottom:4px solid #bd8c3a;"><a href="{E(site)}" style="color:#fffefb;text-decoration:none;font-size:28px;font-weight:bold;">Beyond Illusions</a><div style="font:12px Arial,sans-serif;color:#f2d391;">FACTS · CONTEXT · ANALYSIS</div></div>
<div style="padding:24px 20px;"><p style="font:700 12px Arial,sans-serif;color:#86601f;text-transform:uppercase;">{E(a['category'])} · {E(date)}</p><h1 style="font-size:30px;line-height:1.18;margin:12px 0;">{E(a['title'])}</h1><p style="font-size:19px;color:#57616b;">{E(a['description'])}</p><p style="font:14px Arial,sans-serif;">By Eric Sarabia, Esq.</p><hr style="border:0;border-top:1px solid #d9d5ca;">{article}
<p style="margin:26px 0;"><a href="{E(url)}" style="display:inline-block;padding:12px 22px;background:#081a2a;color:#fffefb;font:bold 15px Arial,sans-serif;text-decoration:none;border-radius:4px;border:2px solid #bd8c3a;">{label}</a></p><p style="font:13px Arial,sans-serif;color:#57616b;">{('Read the complete analysis and source references on Beyond Illusions.' if long else 'Visit Beyond Illusions for related analysis.')}</p></div></div>'''


def digest_excerpt(a):
    """A concise, author-provided excerpt for a multi-article email."""
    subtitle = ' '.join(a['description'].split())
    root = lh.fragment_fromstring(a['body'], create_parent='div')
    parts = [subtitle] if subtitle else []
    words = len(subtitle.split())
    for node in root.xpath('.//p'):
        value = ' '.join(node.text_content().split())
        if not value or value == subtitle or value.startswith('By Eric Sarabia'):
            continue
        remaining = 105 - words
        if remaining <= 0:
            break
        tokens = value.split()
        if len(tokens) > remaining:
            value = ' '.join(tokens[:remaining]) + '…'
        parts.append(value)
        break
    return ''.join('<p>' + E(part) + '</p>' for part in parts)


def rss(data, site):
    root = ET.Element('rss', version='2.0')
    channel = ET.SubElement(root, 'channel')
    for key, value in [('title', 'Beyond Illusions'), ('link', site), ('description', 'Independent economic and global affairs analysis by Eric Sarabia, Esq.'), ('language', 'en-us'), ('lastBuildDate', format_datetime(parsedate_to_datetime(data[0]['date'])))]:
        ET.SubElement(channel, key).text = value
    ET.SubElement(channel, '{'+ATOM+'}link', href=site+'newsletter.xml', rel='self', type='application/rss+xml')
    for a in data[:30]:
        item = ET.SubElement(channel, 'item')
        url = site + a['page']
        content = article_email(a, site)
        for key, value in [('title', a['title']), ('link', url), ('pubDate', format_datetime(parsedate_to_datetime(a['date']))), ('category', a['category']), ('description', digest_excerpt(a)), ('{'+CONTENT+'}encoded', content)]:
            ET.SubElement(item, key).text = value
        ET.SubElement(item, 'guid', isPermaLink='true').text = url
    return ET.tostring(root, encoding='unicode', xml_declaration=True)
