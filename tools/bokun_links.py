"""Turn links to TouringBee guide pages (touringbee.com/.../product/<slug>/) into openers of the Bókun checkout window.

Decided 22 Dec 2026: when a page mentions one of our other audio guides, it opens the same Bókun window as the main guide,
through this site's own booking channel. Sources may keep the touringbee.com product link: this script converts it in the
published HTML. The channel, the language and the utm tags are copied from the page's own Bókun button.

Usage: python3 bokun_links.py <dir with published HTML>      (safe to run again)
Left alone: the shop, terms and other touringbee.com pages, and links marked data-no-widget.
"""
import re, os, sys, html, glob
IDS = {
    'peshehodnaya-ekskursiya-po-pize-toskana': '1001665',
    'pisa-city-tour': '1001665',
    'pisa-toscana-recorrido-a-pie-por-la-ciudad': '1001665',
    'stadtrundfahrt-in-pisa': '1001665',
    'tour-della-citta-di-pisa': '1001665',
    'wycieczka-po-pizie': '1001665',
    'fushimi-inari-shrine-walking-tour': '1015821',
    'kioto-peshehodnaya-ekskursiya-po-fusimi-inari-tajsha': '1015821',
    'avignon-city-tour': '1043223',
    'mexico-city-walking-tour': '1096005',
    'luxembourg-city-tour': '1101379',
    'nuremberg-city-tour': '1121830',
    'piesza-wycieczka-po-norymberdze': '1121830',
    'stadtrundfahrt-in-nurnberg': '1121830',
    'tour-a-piedi-della-citta-di-norimberga': '1121830',
    'visita-a-pie-por-la-ciudad-de-nuremberg': '1121830',
    'oslo-city-tour': '1122971',
    'budapest-city-tour': '1123743',
    'ekskursiya-po-budapeshtu': '1123743',
    'recorrido-a-pie-por-budapest': '1123743',
    'stadtrundgang-durch-budapest': '1123743',
    'tour-a-piedi-di-budapest': '1123743',
    'wycieczka-piesza-po-budapeszcie': '1123743',
    'copenhagen-city-tour': '1132909',
    'osaka-city-walking-tour': '1158241',
    'peshehodnaya-ekskursiya-po-osake': '1158241',
    'kotor-city-walking-tour': '1225100',
    'toulouse-city-walking-tour': '1237949',
    'reykjavik-city-walking-tour': '1250141',
    'chichen-itza-tour': '790505',
    'paris-momartre-guide': '790865',
    'paris-momartre-guide-it': '790865',
    'paris-montmartre-guide-de': '790865',
    'paris-montmartre-guide-es': '790865',
    'paris-montmartre-guide-fr': '790865',
    'paris-montmartre-guide-pl': '790865',
    'besichtigung-des-ber-hmten-friedhofs-p-re-lachaise': '791292',
    'ekskursiya-po-kladbischy-per-lashez': '791292',
    'paris-pere-lachaise-cemetery-tour': '791292',
    'visita-al-famoso-cementerio-de-p-re-lachaise': '791292',
    'visita-al-famoso-cimitero-p-re-lachaise': '791292',
    'visita-ao-famoso-cemiterio-pere-lachaise': '791292',
    'visite-du-c-l-bre-cimeti-re-du-p-re-lachaise': '791292',
    'zwiedzanie-s-ynnego-cmentarza-p-re-lachaise': '791292',
    'audiogid-po-luvru': '791294',
    'audioguia-del-louvre': '791294',
    'audioguide-du-louvre': '791294',
    'guia-de-audio-do-louvre': '791294',
    'louvre-audioguida': '791294',
    'louvre-audioguide-auf-deutsch': '791294',
    'paris-louvre-audioguide': '791294',
    'barcelona-gothic-quarter-tour': '791418',
    'city-tour-of-strasbourg': '792505',
    'audiogid-po-prazhskomu-gradu': '829023',
    'audioguide-prager-burg': '829023',
    'chateau-de-prague-audioguide': '829023',
    'prague-castle-audio-guide': '829023',
    'prague-castle-audio-guide-es': '829023',
    'prague-castle-audio-guide-it': '829023',
    'prague-castle-audio-guide-pl': '829023',
    'big-sightseeing-tour-of-paris': '829058',
    'big-sightseeing-tour-of-paris-de': '829058',
    'big-sightseeing-tour-of-paris-es': '829058',
    'big-sightseeing-tour-of-paris-it': '829058',
    'big-sightseeing-tour-of-paris-pl': '829058',
    'big-sightseeing-tour-of-paris-ru': '829058',
    'latin-quarter-tour': '829060',
    'latin-quarter-tour-de': '829060',
    'latin-quarter-tour-es': '829060',
    'obzornaya-progulka-po-vene': '865936',
    'passeio-turistico-em-viena': '865936',
    'vienna-sightseeing-tour': '865936',
    'vienna-sightseeing-tour-de': '865936',
    'vienna-sightseeing-tour-es': '865936',
    'vienna-sightseeing-tour-fr': '865936',
    'vienna-sightseeing-tour-it': '865936',
    'vienna-sightseeing-tour-pl': '865936',
    'audioguida-del-museo-dorsay': '880691',
    'audioguide-fur-das-musee-dorsay': '880691',
    'guia-de-audio-do-museu-d-orsay': '880691',
    'guide-audio-du-musee-dorsay': '880691',
    'muzej-orse-parizh-audiogid-na-vashem-smartfone': '880691',
    'paris-audioguia-del-museo-de-orsay': '880691',
    'paryz-audioprzewodnik-po-muzeum-d-orsay': '880691',
    'prague-old-town-tour': '882849',
    'prague-old-town-tour-pl': '882849',
    'prague-visite-guidee-a-pied-de-la-vieille-ville': '882849',
    'tour-del-centro-storico-di-praga': '882849',
    'tour-durch-die-altstadt-von-prag': '882849',
    'florence-city-tour': '902813',
    'progulka-po-florencii': '902813',
    'stadtrundfahrt-in-florenz': '902813',
    'tour-della-citta-di-firenze': '902813',
    'visita-a-la-ciudad-de-florencia': '902813',
    'visite-a-pied-de-la-ville-de-florence': '902813',
    'wycieczka-po-florencji': '902813',
    'cologne-cathedral-and-old-city-tour': '929261',
    'cologne-cathedral-and-old-city-tour-de': '929261',
    'cologne-cathedral-and-old-city-tour-fr': '929261',
    'cologne-cathedral-and-old-city-tour-it': '929261',
    'cologne-cathedral-and-old-city-tour-pl': '929261',
    'citta-del-messico-audioguida-alle-piramidi-di-teotihuacan': '932445',
    'mexico-pyramids-of-teotihuacan': '932445',
    'new-york-lower-manhattan-tour': '945161',
    'colmar-city-tour': '950179',
    'il-tour-della-citta-di-colmar': '950179',
    'stadtrundfahrt-in-colmar': '950179',
    'visite-de-la-ville-de-colmar': '950179',
    'wycieczka-po-miescie-colmar': '950179',
    'tulum-ruins-walking-tour': '993079',
    'visita-a-piedi-delle-rovine-di-tulum': '993079',
}

A = re.compile(r'<a\b([^>]*?)\bhref="https://(?:www\.)?touringbee\.com/(?:[a-z]{2}/)?product/([^/"?#]+)[^"]*"([^>]*)>')
BTN = re.compile(r'<a\b[^>]*\bbokunButton\b[^>]*>')

def convert(s):
    tags = [b for b in BTN.findall(s) if 'data-src=' in b and 'href="https://widgets.bokun.io' in b]
    if not tags: return s, 0, set()
    href = re.search(r'\bhref="([^"]*)"', tags[0]).group(1); src = re.search(r'\bdata-src="([^"]*)"', tags[0]).group(1)
    n, unknown = 0, set()
    def sub(m):
        nonlocal n
        rest, slug = m.group(1) + ' ' + m.group(3), m.group(2)
        if 'data-no-widget' in rest: return m.group(0)
        if slug not in IDS: unknown.add(slug); return m.group(0)
        n += 1
        put = lambda u: re.sub(r'(utm_content=)[^&"]*', r'\g<1>crosssell-' + IDS[slug], re.sub(r'/experience/\d+', '/experience/' + IDS[slug], u))
        rest = re.sub(r'\s(?:target|rel)="[^"]*"', '', ' ' + rest)
        c = re.search(r'class="([^"]*)"', rest)
        rest = rest.replace(c.group(0), f'class="{c.group(1)} bokunButton"') if c else ' class="bokunButton"' + rest
        return f'<a {" ".join(rest.split())} href="{put(href)}" data-src="{put(src)}">'
    return A.sub(sub, s), n, unknown

def run(root):
    total, files, bad = 0, 0, set()
    for f in sorted(glob.glob(os.path.join(root, '**', '*.html'), recursive=True)):
        raw = open(f, encoding='utf-8', newline='').read()
        out, n, u = convert(raw); bad |= u
        if n: open(f, 'w', encoding='utf-8', newline='').write(out); total += n; files += 1
    print(f'bokun_links: {total} links in {files} pages' + (f'; UNKNOWN GUIDES, add to IDS: {sorted(bad)}' if bad else ''))
    return bad

if __name__ == '__main__': sys.exit(1 if run(sys.argv[1]) else 0)
