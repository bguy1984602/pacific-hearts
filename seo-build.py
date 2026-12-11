"""Render public editorial pages only; member/auth/payment files are never written."""
import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASE = 'https://pacificheartsdating.com'
PAGES = json.loads((ROOT / 'seo-pages.json').read_text())
FILIPINO = json.loads((ROOT / 'seo-filipino-page.json').read_text())
ALL = PAGES + [FILIPINO]
BY_SLUG = {p['slug']: p for p in ALL}
path = lambda p: '/' + p['slug'] + '.html'
e = lambda value: escape(str(value), quote=True)
dump = lambda value: json.dumps(value, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')

def cards(pages):
    return ''.join(f'<a class="guide-card" href="{path(p)}"><strong>{e(p["label"])}</strong><span>{e(p["description"])}</span></a>' for p in pages)

def metadata(p, fil=False):
    alternatives = ''
    if p.get('translation'):
        en_page = p if not fil else BY_SLUG[p['translation']]
        fil_page = p if fil else BY_SLUG[p['translation']]
        alternatives = f'<link rel="alternate" hreflang="en-PH" href="{BASE+path(en_page)}"><link rel="alternate" hreflang="tl-PH" href="{BASE+path(fil_page)}"><link rel="alternate" hreflang="x-default" href="{BASE+path(en_page)}">'
    return f'''<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#fff8f5"><meta name="robots" content="index,follow"><meta name="referrer" content="strict-origin-when-cross-origin"><title>{e(p['title'])}</title><meta name="description" content="{e(p['description'])}"><link rel="canonical" href="{BASE+path(p)}">{alternatives}<meta property="og:type" content="website"><meta property="og:site_name" content="Pacific Hearts"><meta property="og:title" content="{e(p['title'])}"><meta property="og:description" content="{e(p['description'])}"><meta property="og:url" content="{BASE+path(p)}"><meta property="og:locale" content="{'tl_PH' if fil else 'en_US'}"><meta property="og:locale:alternate" content="{'en_US' if fil else 'en_PH'}"><meta name="twitter:card" content="summary"><meta name="twitter:title" content="{e(p['title'])}"><meta name="twitter:description" content="{e(p['description'])}"><link rel="stylesheet" href="/dating-guides.css?v=20261203">'''

def render(p):
    fil = p is FILIPINO
    lang = 'fil-PH' if fil else ('en-PH' if p.get('translation') else 'en')
    t = (lambda en, tl: tl if fil else en)
    org = {'@type':'Organization','@id':BASE+'/#organization','name':'Pacific Hearts','url':BASE+'/', 'areaServed':[{'@type':'Country','name':'Philippines'},{'@type':'Country','name':'United States'}]}
    schema = {'@context':'https://schema.org','@graph':[
        {'@type':'WebPage','@id':BASE+path(p)+'#page','name':p['title'],'description':p['description'],'url':BASE+path(p),'inLanguage':lang,'isAccessibleForFree':True,'isPartOf':{'@type':'WebSite','name':'Pacific Hearts','url':BASE+'/'},'mainEntity':{'@id':BASE+path(p)+'#article'},'breadcrumb':{'@id':BASE+path(p)+'#breadcrumbs'}},
        {'@type':'Article','@id':BASE+path(p)+'#article','headline':p['heading'],'description':p['description'],'inLanguage':lang,'mainEntityOfPage':BASE+path(p),'author':{'@id':BASE+'/#organization'},'publisher':{'@id':BASE+'/#organization'},'audience':{'@type':'PeopleAudience','requiredMinAge':18}},
        {'@type':'BreadcrumbList','@id':BASE+path(p)+'#breadcrumbs','itemListElement':[{'@type':'ListItem','position':1,'name':t('Home','Unang pahina'),'item':BASE+'/'},{'@type':'ListItem','position':2,'name':p['label'],'item':BASE+path(p)}]},org]}
    sections = ''.join(f'<section class="guide-section"><h2>{e(s["heading"])}</h2>'+''.join(f'<p>{e(v)}</p>' for v in s['paragraphs'])+'</section>' for s in p['sections'])
    translation = ''
    if p.get('translation'):
        other = BY_SLUG[p['translation']]
        translation = f'<a class="language-link" lang="{"en" if fil else "fil"}" href="{path(other)}">{t("Basahin sa Filipino", "Read this guide in English")}</a>'
    sidebar = t('''<span class="eyebrow">Current membership terms</span><h2>Free access, clearly explained.</h2><p><strong>Filipinas always receive free access.</strong> Registration, profile browsing and messaging will remain free for everyone for the foreseeable future, including American members.</p><ul><li>No coins or credits</li><li>No hidden premium messaging charges</li><li>No advertisements</li><li>Contact sharing is allowed, never required</li></ul><p>No subscription or payment details are required. There is no scheduled end date.</p><a href="/membership.html">Read the current membership terms</a>''', '''<span class="eyebrow">Kasalukuyang membership</span><h2>Malinaw ang libreng access.</h2><p><strong>Palaging libre ang access ng mga Filipina.</strong> Libre para sa lahat, kasama ang mga Amerikano, ang pagsali, pagtingin sa mga profile at pagpapadala ng mensahe.</p><ul><li>Walang coins o credits</li><li>Walang patagong premium messaging fee</li><li>Walang advertisements</li><li>Puwedeng magpalitan ng contact details, pero hindi ito kailangan</li></ul><p>Walang subscription at hindi kailangang magbigay ng detalye ng pagbabayad. Walang itinakdang petsa para sa pagtatapos ng libreng access.</p><a href="/membership.html" lang="en">Basahin ang membership terms sa English</a>''')
    safety = t('<h2>Your pace. Your boundaries.</h2><p>Adults 18+ only. Nudity and profanity are prohibited. Use report and block if someone makes you uncomfortable. Never share passwords or send money to prove interest.</p><p>Real member profiles and photos are available only to signed-in members. No match, reply, member availability or relationship outcome is guaranteed.</p>', '<h2>Igagalang ang iyong pasya.</h2><p>Para sa 18+ lamang. Bawal ang nudity at profanity. Gamitin ang report at block kung may nanggugulo. Huwag magbigay ng password o magpadala ng pera para patunayan ang interes mo.</p><p>Makikita lamang ng naka-sign in na miyembro ang tunay na profile at larawan. Walang garantisadong match, sagot, bilang ng makikilala o resulta ng relasyon.</p>')
    related = [BY_SLUG[slug] for slug in p['related']]
    # The Filipino page links to English editorial guides explicitly; it is a real
    # translated page, not an automatic language redirect or a doorway.
    related_lang = ' lang="en"' if fil else ''
    return f'''<!doctype html><html lang="{lang}"><head>{metadata(p,fil)}<script type="application/ld+json">{dump(schema)}</script></head><body>
<a class="skip-link" href="#content">{t('Skip to content','Dumiretso sa nilalaman')}</a><header class="guide-header"><div class="wrap guide-nav"><a href="/" class="brand" lang="en">♥ Pacific <span>Hearts</span></a><nav aria-label="{t('Main navigation','Pangunahing menu')}"><a href="/#dating-guides">{t('Dating guides','Mga gabay')}</a><a href="/membership.html">{t('Membership terms','Membership terms (English)')}</a><a class="btn outline" href="/register.html?mode=signin">{t('Sign in','Mag-sign in')}</a></nav></div></header>
<main id="content"><nav class="wrap breadcrumbs" aria-label="Breadcrumb"><a href="/">{t('Home','Unang pahina')}</a><span aria-hidden="true">›</span><span aria-current="page">{e(p['label'])}</span></nav><article>
<header class="guide-hero"><div class="wrap guide-hero-grid"><div><span class="eyebrow">{t('Philippines & United States · Adults 18+','Pilipinas at United States · Para sa 18+')}</span><h1>{e(p['heading'])}</h1><p class="lead">{e(p['intro'])}</p><div class="guide-actions"><a class="btn" href="/register.html?mode=signup">{t('Create your free account','Gumawa ng libreng account')}</a><a class="btn outline" href="/membership.html">{t('Read membership terms','Basahin ang membership terms')}</a></div><p class="offer-note">{t('Filipinas always free · Free for everyone for the foreseeable future','Palaging libre para sa mga Pilipina · Libre rin para sa lahat')}</p>{translation}</div><div class="heart-panel" aria-label="{t('Decorative heart illustration, not a member profile','Dekorasyong puso, hindi profile ng miyembro')}"><span class="symbol" aria-hidden="true">♡</span><strong>{e(p['theme'])}</strong><p>{t('Meaningful connections across the Pacific.','Makabuluhang pagkakilala sa magkabilang panig ng Pacific.')}</p></div></div></header>
<div class="wrap guide-columns"><div class="guide-article">{sections}<section class="guide-section guide-checklist"><h2>{e(p['checklistHeading'])}</h2><ul>{''.join('<li>'+e(v)+'</li>' for v in p['checklist'])}</ul></section></div><aside aria-label="{t('Membership and community information','Membership at komunidad')}"><section class="terms-card">{sidebar}</section><section class="terms-card">{safety}</section></aside></div>
<section class="wrap guide-faq"><h2>{t('Questions about Pacific Hearts','Mga tanong tungkol sa Pacific Hearts')}</h2>{''.join('<details><summary>'+e(q)+'</summary><p>'+e(a)+'</p></details>' for q,a in p['faq'])}</section>
<nav class="wrap guide-related" aria-label="{t('Related dating guides','Iba pang gabay')}"><h2>{t('Keep exploring','Iba pang mababasa')}</h2>{'<p>Ang mga sumusunod na gabay ay nasa English.</p>' if fil else ''}<div class="guide-card-grid"{related_lang}>{cards(related)}</div><a href="/#dating-guides">{t('All Pacific Hearts dating guides','Lahat ng gabay sa Pacific Hearts')}</a></nav>
<section class="guide-final"><div class="wrap"><h2>{t('A thoughtful introduction is a good beginning.','Magsimula sa tapat na pagpapakilala.')}</h2><p>{t('Create a real profile and get to know people at your own pace. Pacific Hearts is a founding community, with no promises about membership numbers or relationship outcomes.','Gumawa ng tunay na profile at makipagkilala sa sarili mong bilis. Bagong komunidad pa ang Pacific Hearts; walang pangakong bilang ng miyembro o tiyak na resulta ng relasyon.')}</p><a class="btn" href="/register.html?mode=signup">{t('Join Pacific Hearts for free','Sumali nang libre')}</a></div></section>
</article></main><footer class="guide-footer"><div class="wrap"><p><span lang="en">Pacific Hearts</span> · {t('Adults 18+ · Meaningful international relationships','Para sa 18+ · Makabuluhang international relationships')}<br>{t('No coins, credits, hidden premium messaging charges or advertisements.','Walang coins, credits, patagong premium messaging fee o advertisements.')}</p><nav aria-label="Footer"><a href="/">{t('Home','Unang pahina')}</a> · <a href="/membership.html">{t('Membership','Membership (English)')}</a> · <a href="mailto:contact@pacificheartsdating.com">{t('Contact us','Makipag-ugnayan')}</a></nav></div></footer></body></html>'''

for page in ALL:
    output = ROOT / (page['slug'] + '.html')
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(render(page))

# Preserve all existing homepage sections, inline scripts, links and sign-up flow.
home = ROOT / 'index.html'
html = home.read_text()
hub = '<!-- PH-GUIDES-START --><section class="ph-guides-hub" id="dating-guides"><div class="wrap"><div class="eyebrow">Get to know Pacific Hearts</div><h2>Practical guides for meaningful connections.</h2><p>Read about free access, dating without coins or credits, thoughtful introductions and long-distance Filipino American relationships. These public guides contain advice and current membership information, not member profiles or success statistics.</p><nav class="guide-card-grid" aria-label="Pacific Hearts dating guides">'+cards([BY_SLUG['free-dating-site-for-filipinas']] + [p for p in PAGES if p['slug'] != 'free-dating-site-for-filipinas'])+'</nav><p lang="fil"><a href="/libreng-dating-site-para-sa-filipina.html">Libreng dating site para sa Filipina: basahin ang gabay sa Filipino.</a></p></div></section><!-- PH-GUIDES-END -->'
if '<!-- PH-GUIDES-START -->' in html:
    html = re.sub(r'<!-- PH-GUIDES-START -->.*?<!-- PH-GUIDES-END -->',lambda _:hub,html,flags=re.S)
else:
    html = html.replace('</main>',hub+'</main>')
home_title = 'Free Filipina & American Dating | Pacific Hearts'
home_desc = 'Meet Filipinas and Americans for meaningful relationships. Join, browse and message free for the foreseeable future. Filipinas always free. Adults 18+.'
html = re.sub(r'<title>.*?</title>','<title>'+e(home_title)+'</title>',html,count=1,flags=re.S)
html = re.sub(r'<meta name="description" content="[^"]*">','<meta name="description" content="'+e(home_desc)+'">',html,count=1)
extras = '<!-- PH-SEO-START --><meta name="robots" content="index,follow"><meta property="og:type" content="website"><meta property="og:site_name" content="Pacific Hearts"><meta property="og:title" content="'+e(home_title)+'"><meta property="og:description" content="'+e(home_desc)+'"><meta property="og:url" content="'+BASE+'/"><meta property="og:locale" content="en_US"><meta property="og:locale:alternate" content="en_PH"><meta name="twitter:card" content="summary"><meta name="twitter:title" content="'+e(home_title)+'"><meta name="twitter:description" content="'+e(home_desc)+'"><script type="application/ld+json">'+dump({'@context':'https://schema.org','@type':'WebSite','name':'Pacific Hearts','url':BASE+'/','description':home_desc,'inLanguage':'en','isAccessibleForFree':True})+'</script><style>.ph-community-announcement{max-width:620px;margin:22px 0 0;border:1px solid #f0d3dd;border-left:4px solid #ad3458;border-radius:16px;background:#fff;padding:clamp(15px,3vw,24px);box-shadow:0 8px 22px #7c29510b}.ph-community-announcement h2{color:#922a4b;font-size:clamp(19px,3vw,24px);letter-spacing:-.025em;margin:0 0 9px;line-height:1.2}.ph-community-announcement p{color:#404d60;font-size:15px;line-height:1.5;margin:8px 0}.ph-community-announcement p:last-child{margin-bottom:0}.ph-audience{margin:12px 0;display:flex;align-items:center;column-gap:8px;flex-wrap:wrap;color:#596678}.ph-audience a{display:inline-flex;align-items:center;min-height:44px;color:#ad3458;text-underline-offset:3px}.ph-audience a:focus-visible{outline:3px solid #843052;outline-offset:3px}.ph-guides-hub .guide-card-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px;margin:28px 0}.ph-guides-hub .guide-card{display:block;text-decoration:none;background:white;border:1px solid #f0dde0;border-radius:20px;padding:24px}.ph-guides-hub .guide-card strong{display:block;color:#ad3458;font-size:19px;line-height:1.35;margin-bottom:12px}.ph-guides-hub .guide-card span{display:block;color:#596678;font-size:16px;line-height:1.7}.ph-guides-hub a:focus-visible{outline:3px solid #843052;outline-offset:4px}.ph-guides-hub>div>p{max-width:780px}.ph-guides-hub p a{color:#ad3458}@media(max-width:900px){.ph-guides-hub .guide-card-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}@media(max-width:650px){.ph-guides-hub .guide-card-grid{grid-template-columns:1fr}}</style><!-- PH-SEO-END -->'
if '<!-- PH-SEO-START -->' in html:
    html = re.sub(r'<!-- PH-SEO-START -->.*?<!-- PH-SEO-END -->',lambda _:extras,html,flags=re.S)
else:
    html = html.replace('</head>',extras+'</head>')
if 'href="#dating-guides">Dating guides</a>' not in html:
    html = html.replace('<a href="#how">How it works</a>','<a href="#how">How it works</a><a href="#dating-guides">Dating guides</a>')
announcement = "<aside class=\"ph-community-announcement\" aria-labelledby=\"community-announcement-heading\"><h2 id=\"community-announcement-heading\">We're new, and we're growing together!</h2><p>Pacific Hearts is a new international dating community, and we're working hard to welcome genuine members from the Philippines and the United States.</p><p>Our community is still growing, and we appreciate your patience, support and willingness to be part of our journey from the beginning.</p><p><strong>Joining, browsing profiles and messaging will remain completely free for everyone for the foreseeable future.</strong></p><p><strong>Filipinas will always have free access.</strong></p><p>We encourage you to invite your friends and help us build a welcoming community where genuine friendships and meaningful relationships can begin.</p><p><strong>No subscriptions. No coins. No credits. No hidden fees. No advertisements.</strong></p></aside>"
if 'id="community-announcement-heading"' not in html:
    html = html.replace('<div class="heroactions">', announcement + '<div class="heroactions">', 1)
audience = '<p class="ph-audience"><a href="/free-dating-site-for-filipinas.html"><strong>For Filipinas: free membership and messaging</strong></a> · <a lang="fil" href="/libreng-dating-site-para-sa-filipina.html">Basahin sa Filipino</a></p>'
if '<p class="ph-audience">' not in html:
    html = html.replace('<div class="promise">', audience + '<div class="promise">', 1)
home.write_text(html)

membership = ROOT / 'membership.html'
html = membership.read_text()
html = re.sub(r'<title>.*?</title>','<title>Free Membership | Pacific Hearts</title>',html,count=1,flags=re.S)
if '<meta name="description"' not in html:
    html=html.replace('</head>','<meta name="description" content="Join, browse and message free for the foreseeable future. Filipinas always have free access. No subscriptions, coins, credits, hidden fees or ads."><meta name="robots" content="index,follow"><link rel="canonical" href="'+BASE+'/membership.html"></head>')
if 'id="membership-guides"' not in html:
    html=html.replace('</main>','<section id="membership-guides"><h2>Understand the offer and plan your introduction.</h2><p>Read the <a href="/free-filipino-dating-site.html">guide to free dating and messaging</a>, learn about <a href="/filipino-dating-without-coins-or-credits.html">dating without coins or credits</a>, or explore <a href="/#dating-guides">all relationship guides</a>.</p></section></main>')
membership.write_text(html)

existing = ['/', '/membership.html']
urls = existing + [path(p) for p in ALL]
# Dates track meaningful edits, not regeneration dates.
last_modified = {url: '2026-12-11' for url in urls}
def url_entry(url):
    lastmod = f'<lastmod>{last_modified[url]}</lastmod>' if url in last_modified else ''
    return f'  <url><loc>{BASE+url}</loc>{lastmod}</url>\n'
(ROOT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(url_entry(url) for url in urls)+'</urlset>\n')
print(f'Rendered {len(PAGES)} distinct English guides and 1 Filipino translation; sitemap contains {len(urls)} public URLs.')
