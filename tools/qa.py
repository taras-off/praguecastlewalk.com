"""QA gate for the static site (brief section 8). Usage: python3 qa.py <public_dir>"""
import sys, os, re, json, html, glob
P = sys.argv[1]; errs = []; warn = []
pages = sorted(glob.glob(os.path.join(P, '**', '*.html'), recursive=True))
def rel(f): return '/' + os.path.relpath(f, P).replace('index.html', '')
exists = lambda u: os.path.exists(os.path.join(P, u.lstrip('/'), 'index.html')) or os.path.exists(os.path.join(P, u.lstrip('/'))) or os.path.exists(os.path.join(P, u.lstrip('/') + '.html'))
BAD = ['gimignano', 'tuscany', 'coming soon', 'not yet published', 'TODO', 'PRODUCTION NOTES', 'ЗАМЕТКИ', 'href="#audio"', '{', 'VIATOR']
mixed = re.compile(r'\b(?=\w*[A-Za-z])(?=\w*[А-Яа-яЁё])\w+\b')
for f in pages:
    s = open(f, encoding='utf-8').read(); u = rel(f)
    body = re.sub(r'(?s)<(script|style)[^>]*>.*?</\1>', '', s)
    for b in BAD:
        if (b in body if b == 'TODO' else b.lower() in body.lower()) and not (b == '{' ): errs.append(f'{u}: contains "{b}"')
    if re.search(r'\{[a-z_]+\}', body): errs.append(f'{u}: unformatted placeholder {re.search(r"\{[a-z_]+\}", body).group(0)}')
    m = re.search(r'<title>(.*?)</title>', s)
    if not m: errs.append(f'{u}: no title')
    elif len(html.unescape(m.group(1))) > 60 and '404' not in u: errs.append(f'{u}: title {len(html.unescape(m.group(1)))} chars: {html.unescape(m.group(1))}')
    if '404' not in u and 'rel="canonical"' not in s: errs.append(f'{u}: no canonical')
    md = re.search(r'name="description" content="(.*?)"', s)
    if md and '404' not in u and not (110 <= len(html.unescape(md.group(1))) <= 165) and 'privacy' not in u and 'disclosure' not in u: warn.append(f'{u}: meta {len(html.unescape(md.group(1)))} chars')
    for j in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
        try: json.loads(j)
        except Exception as e: errs.append(f'{u}: bad JSON-LD {e}')
    for href in re.findall(r'href="(/[^"#]*)', s):
        if href.startswith('//'): continue
        if not exists(href): errs.append(f'{u}: broken internal link {href}')
    for src in re.findall(r'src="(/[^"]+)"', s):
        if not os.path.exists(os.path.join(P, src.lstrip('/'))): errs.append(f'{u}: missing asset {src}')
    for a in re.findall(r'<a [^>]*href="https?://[^"]*(?:getyourguide|tiqets|booking\.com|headout)[^"]*"[^>]*>', s):
        if 'sponsored' not in a: errs.append(f'{u}: OTA link without rel=sponsored')
        if not re.search(r'partner_id=|partner=touringbee|aid=1437498', a): errs.append(f'{u}: OTA link without affiliate tag: {a[:120]}')
    for a in re.findall(r'<a [^>]*class="[^"]*bokunButton[^"]*"[^>]*>', s):
        if 'data-src=' not in a: errs.append(f'{u}: bokun button without data-src')
    if 'bokunButton' not in s and 'privacy' not in u and 'disclosure' not in u and '404' not in u: errs.append(f'{u}: no Bókun button')
    for w in set(mixed.findall(re.sub(r'<[^>]+>', ' ', body))): errs.append(f'{u}: mixed alphabet word "{w}"')
    for img in re.findall(r'<img [^>]*>', s):
        if 'width=' not in img or 'height=' not in img: errs.append(f'{u}: img without size {img[:80]}')
        if 'alt=' not in img: errs.append(f'{u}: img without alt')
sm = open(os.path.join(P, 'sitemap.xml')).read()
for loc in re.findall(r'<loc>https://[^/]+(/[^<]*)</loc>', sm):
    if not exists(loc): errs.append(f'sitemap: {loc} missing')
print(f'{len(pages)} pages, {len(errs)} errors, {len(warn)} warnings')
for e in errs[:80]: print('ERR ', e)
for w in warn[:40]: print('WARN', w)
sys.exit(1 if errs else 0)
