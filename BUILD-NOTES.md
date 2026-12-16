# praguecastlewalk.com — build notes

- Rebuild: `pip install markdown pillow && python3 build.py` → writes `public/` (Cloudflare output dir = `public`, no build command; see wrangler.jsonc).
- Content: `content/<lang>/NN-slug.md` (front matter: slug, seo_title, meta). EN master first; a language is published once `content/<lang>/` exists. No PT: neither guide has a Portuguese version.
- Two products, one Bókun channel `6cf0e6e9-3a29-4978-901a-553ac8ac3748` (id 464654, created 16 Dec 2026):
  - `[text](#audio)` → experience `829023` (praguet1, Prague Castle, 20 stops, ~1.5 h audio, start Hradčany Square)
  - `[text](#audio2)` → experience `882849` (praguet2, Old Town, 27 stops, ~2.5 h audio, Powder Tower → Malá Strana)
  - `&lang=` on non-EN pages (data-src and href query). Lazy loader with mobile first-tap replay (from the SG/Buda template).
- Facts verified 16 Dec 2026: hrad.cz (tickets page, price list PDF valid from 1 Mar 2024, opening hours both seasons, how to get here), prague.eu (guard, 24 Dec, Christmas Stroll), pid.cz (tariff from 1 Jan 2026). Annual re-check: Dec 2027.
- Images: praguet1/praguet2 promo photos from touringbee.com media (our own product images).
- QA: `python3 tools/qa.py public` before every push.
- Analytics: GA4 via Cloudflare Zaraz on the zone — no code in the site.

## Deployment (16 Dec 2026)
- Cloudflare Worker `praguecastlewalk-com` (static assets from ./public), auto-deploys on push to main.
- Zone praguecastlewalk.com on Cloudflare (NS nile/opal.ns.cloudflare.com set at Namecheap). Custom domains: praguecastlewalk.com, www.praguecastlewalk.com; redirect rule www → root (301).
- Zaraz: GA4 G-VT08P699TS (shared network property), TB click events tag, consent modal in 8 languages — copied from budacastleguide.com.
- Search Console: sc-domain:praguecastlewalk.com verified by DNS TXT; sitemap.xml submitted.
