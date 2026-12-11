"""Checks public SEO pages, links, language annotations and protected files."""
import json
import re
import subprocess
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

ROOT=Path(__file__).resolve().parent
BASE='https://pacificheartsdating.com'
BASELINE='c62e8e11fdf261bc78fff3912287c940e1cee78b'
pages=json.loads((ROOT/'seo-pages.json').read_text())
fil=json.loads((ROOT/'seo-filipino-page.json').read_text())
all_pages=pages+[fil]

class Page(HTMLParser):
    def __init__(self,text):
        super().__init__(convert_charrefs=True);self.tags=[];self.h1=0;self.schema=[];self.ld=False;self.feed(text)
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs);self.tags.append((tag,attrs))
        if tag=='h1':self.h1+=1
        if tag=='script' and attrs.get('type')=='application/ld+json':self.ld=True
    def handle_data(self,text):
        if self.ld:self.schema.append(json.loads(text))
    def handle_endtag(self,tag):
        if tag=='script':self.ld=False

def old(name):return subprocess.check_output(['git','show',BASELINE+':'+name],cwd=ROOT)
titles=set();descriptions=set();headings=set()
home=(ROOT/'index.html').read_text()
sitemap=ET.fromstring((ROOT/'sitemap.xml').read_text())
urls=[node.text for node in sitemap.findall('{*}url/{*}loc')]
assert len(urls)==len(set(urls))==12
assert BASE+'/' in urls and BASE+'/membership.html' in urls
assert all(n.find('{*}lastmod').text=='2026-12-11' for n in sitemap.findall('{*}url'))
for p in all_pages:
    path='/'+p['slug']+'.html'
    text=(ROOT/(p['slug']+'.html')).read_text()
    parsed=Page(text)
    assert parsed.h1==1,path
    assert ('link',{'rel':'canonical','href':BASE+path}) in parsed.tags
    assert ('meta',{'name':'robots','content':'index,follow'}) in parsed.tags
    assert any(tag=='meta' and a.get('name')=='viewport' for tag,a in parsed.tags)
    assert any(tag=='meta' and a.get('name')=='description' and a.get('content')==p['description'] for tag,a in parsed.tags)
    assert len(parsed.schema)==1
    nodes=parsed.schema[0]['@graph']
    assert [n['@type'] for n in nodes]==['WebPage','Article','BreadcrumbList','Organization']
    assert nodes[0]['url']==BASE+path
    assert 'aggregateRating' not in text and 'reviewCount' not in text
    assert path in home and BASE+path in urls
    assert not any(t=='form' for t,a in parsed.tags)
    assert not any(t=='script' and a.get('type')!='application/ld+json' for t,a in parsed.tags)
    for tag,a in parsed.tags:
        if tag not in ['a','link']:continue
        href=a.get('href','');u=urlsplit(href)
        if u.scheme or href.startswith('#'):continue
        local=ROOT/u.path.lstrip('/')
        if u.path.endswith('/'):local=local/'index.html'
        assert local.exists(),(path,href)
        if u.fragment and local.suffix=='.html':assert 'id="'+u.fragment+'"' in local.read_text(),href
    if p.get('translation'):
        alts={a.get('hreflang'):a.get('href') for t,a in parsed.tags if t=='link' and a.get('rel')=='alternate'}
        assert alts=={'en-PH':BASE+'/free-dating-site-for-filipinas.html','tl-PH':BASE+'/libreng-dating-site-para-sa-filipina.html','x-default':BASE+'/free-dating-site-for-filipinas.html'}
    titles.add(p['title']);descriptions.add(p['description']);headings.add(p['heading'])
assert len(titles)==len(descriptions)==len(headings)==10
for i,a in enumerate(pages):
    wa=set(re.findall(r'\w+',' '.join(v for s in a['sections'] for v in s['paragraphs']).lower()))
    for b in pages[i+1:]:
        wb=set(re.findall(r'\w+',' '.join(v for s in b['sections'] for v in s['paragraphs']).lower()))
        assert len(wa&wb)/len(wa|wb)<.65,(a['slug'],b['slug'])

# Every pre-existing executable/member/security/payment asset remains exact.
tracked=subprocess.check_output(['git','ls-tree','-r','--name-only',BASELINE],cwd=ROOT,text=True).splitlines()
for name in tracked:
    if name in ['index.html','membership.html','register.html','app.html','sitemap.xml']:continue
    assert (ROOT/name).read_bytes()==old(name),name
def markup_scripts(raw):
    return re.findall(r'<script\b[^>]*>.*?</script>',raw,flags=re.S|re.I)
def link_hrefs(raw):
    return set(re.findall(r'<a\b[^>]*\bhref="([^"]+)"',raw,flags=re.I))
for name in ['index.html','membership.html','register.html','app.html']:
    before=old(name).decode()
    after=(ROOT/name).read_text()
    # The original deployment baseline excludes guide metadata JSON-LD.
    assert markup_scripts(before)==[s for s in markup_scripts(after) if 'application/ld+json' not in s], name
    assert link_hrefs(before)<=link_hrefs(after),name
assert home.count('id="community-announcement-heading"')==1
ann=re.search(r'<aside class="ph-community-announcement".*?</aside>',home,flags=re.S)
assert ann and home[ann.end():].startswith('<div class="heroactions">')
expected = ["We're new, and we're growing together!","Pacific Hearts is a new international dating community, and we're working hard to welcome genuine members from the Philippines and the United States.","Our community is still growing, and we appreciate your patience, support and willingness to be part of our journey from the beginning.","Joining, browsing profiles and messaging will remain completely free for everyone for the foreseeable future.","Filipinas will always have free access.","We encourage you to invite your friends and help us build a welcoming community where genuine friendships and meaningful relationships can begin.","No subscriptions. No coins. No credits. No hidden fees. No advertisements."]
assert expected==[re.sub('<[^>]+>','',t) for t in re.findall(r'<(?:h2|p)\b[^>]*>(.*?)</(?:h2|p)>',ann.group(),flags=re.S)]
for name in ['index.html','membership.html','register.html','app.html']+[p['slug']+'.html' for p in all_pages]:
    assert not re.search(r'founding launch|founding-launch|free during launch|future optional paid', (ROOT/name).read_text(), re.I),name
assert 'Y76tvrHKKgv4y6J9S3tflfw33XqeSB13ci-qJFtcH-s' in home
assert (ROOT/'robots.txt').read_bytes()==old('robots.txt')
assert 'Sitemap: '+BASE+'/sitemap.xml' in (ROOT/'robots.txt').read_text()
print('PASS: 10 distinct pages; metadata, schema, local links, language alternates, 12 sitemap URLs, crawl directives and unchanged protected assets.')
