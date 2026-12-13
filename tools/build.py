#!/usr/bin/env python3
"""Build the Second Fitting site from data/items.json.

Writes public/index.html, one page per piece in public/p/, sitemap.xml,
robots.txt and the Google Merchant Center feed (public/feed/products.xml).
To mark a piece sold: delete it from data/items.json and run this script.
"""
import json, os, html, glob
from datetime import date
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://thesecondfitting.com"
EMAIL = "hello@thesecondfitting.com"
items = json.load(open(os.path.join(ROOT, "data/items.json")))
pub = os.path.join(ROOT, "public")
e = html.escape

def usd(n):
    return "${:,.2f}".format(n).replace(".00", "")

# index
tpl = open(os.path.join(ROOT, "data/index.tpl.html")).read()
slim = [{k: v for k, v in o.items() if k not in ("t",)} for o in items]
open(os.path.join(pub, "index.html"), "w").write(
    tpl.replace("__ITEMS__", json.dumps(slim, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c"))
       .replace("__SOLD__", json.dumps(json.load(open(os.path.join(ROOT, "data/sold.json"))) if os.path.exists(os.path.join(ROOT, "data/sold.json")) else [], ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")))

# item pages
os.makedirs(os.path.join(pub, "p"), exist_ok=True)
for f in glob.glob(os.path.join(pub, "p", "*.html")):
    os.remove(f)
CSS = """:root{color-scheme:light dark;--bg:light-dark(#fff,#121110);--ink:light-dark(#171512,#efebe5);--mute:light-dark(#6b655d,#a49d93);--line:light-dark(#e6e1da,#2c2925);--card:light-dark(#f4f1ec,#1d1b19);--acc:light-dark(#7a1f2b,#e0808c);--accink:light-dark(#fff,#1a0b0e)}
*{box-sizing:border-box;min-width:0}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 "Inter Tight",system-ui,sans-serif}
.wrap{max-width:1100px;margin:0 auto;padding:0 max(4vw,16px)}.top{display:flex;justify-content:space-between;align-items:center;padding-block:18px;border-bottom:1px solid var(--line)}
.logo{font-family:"Bodoni Moda",Didot,serif;font-weight:500;font-size:21px;letter-spacing:.2em;text-transform:uppercase;color:inherit;text-decoration:none}
.top a.back{color:var(--mute);text-decoration:none;font-size:15px}
.pd{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:clamp(20px,4vw,56px);padding-block:clamp(24px,4vw,48px)}
@media(max-width:760px){.pd{grid-template-columns:1fr}}
.slides{display:flex;overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none;border-radius:8px;background:var(--card);aspect-ratio:4/5}.slides::-webkit-scrollbar{display:none}
.slides img{flex:0 0 100%;width:100%;height:100%;object-fit:contain;scroll-snap-align:start;display:block}
.thumbs{display:flex;gap:6px;overflow-x:auto;margin-top:8px;scrollbar-width:thin}.thumbs button{flex:0 0 64px;height:80px;padding:0;border:1px solid var(--line);border-radius:4px;background:var(--card);cursor:pointer;overflow:hidden}.thumbs img{width:100%;height:100%;object-fit:cover;display:block}
.br{font-weight:600;font-size:15px}h1{font-family:"Instrument Serif",Georgia,serif;font-weight:400;font-size:clamp(30px,4vw,42px);line-height:1.05;margin:4px 0 14px}
.price{font-family:"Instrument Serif",serif;font-size:32px}.price s{font-family:"Inter Tight",sans-serif;font-size:16px;color:var(--mute);margin-left:10px}
dl{display:grid;grid-template-columns:auto 1fr;gap:6px 16px;margin:18px 0}dt{color:var(--mute)}dd{margin:0}
.buy{display:inline-flex;align-items:center;justify-content:center;min-height:50px;padding:0 28px;border-radius:999px;background:var(--acc);color:var(--accink);font-weight:600;text-decoration:none}
.note{color:var(--mute);font-size:14px;margin-top:12px}footer{padding:28px 0 40px;color:var(--mute);font-size:14px;border-top:1px solid var(--line)}"""
for o in items:
    title = f"{o['b'] or ''} {o['n']}".strip()
    retail = f"<s>Retail {usd(o['r'])}</s>" if o.get("r") else ""
    subject = f"Buying: {title} ({o['id']})"
    body = f"Hi, I'd like to buy the {title}{' (size '+o['s']+')' if o['s'] else ''} for {usd(o['p'])}, item {o['id']}. Please send me a payment link with shipping."
    from urllib.parse import quote
    mail = f"mailto:{EMAIL}?subject={quote(subject)}&body={quote(body)}"
    cond = "https://schema.org/NewCondition" if o['c'].lower().startswith("new") else "https://schema.org/UsedCondition"
    ld = {"@context": "https://schema.org", "@type": "Product", "name": title, "image": f"{SITE}/ig/p/{o['id']}.jpg",
          "description": o['t'], "sku": o['id'], "brand": {"@type": "Brand", "name": o['b'] or "Second Fitting"},
          "color": o.get('col') or None, "size": o['s'] or None,
          "offers": {"@type": "Offer", "price": f"{o['p']:.2f}", "priceCurrency": "USD", "availability": "https://schema.org/InStock",
                     "itemCondition": cond, "url": f"{SITE}/p/{o['slug']}.html"}}
    ld = {k: v for k, v in ld.items() if v is not None}
    rows = [("Size", o['s'] or "See photos"), ("Condition", o['c']), ("Category", o['cat'])]
    if o.get('col'): rows.append(("Colour", o['col']))
    rows.append(("Shipping", "Tracked from Los Angeles, quoted with your payment link"))
    page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}{', size '+e(o['s']) if o['s'] else ''} · {usd(o['p'])} | Second Fitting</title>
<meta name="description" content="{e(o['t'])}. {e(o['c'])}. {usd(o['p'])}{(' (retail '+usd(o['r'])+')') if o.get('r') else ''}. Ships tracked from Los Angeles.">
<link rel="canonical" href="{SITE}/p/{o['slug']}.html">
<meta property="og:title" content="{e(title)} · {usd(o['p'])}"><meta property="og:image" content="{SITE}/ig/p/{o['id']}.jpg"><meta property="og:type" content="product">
<link href="https://fonts.googleapis.com/css2?family=Bodoni+Moda:opsz,wght@6..96,500&family=Instrument+Serif&family=Inter+Tight:wght@400;600&display=swap" rel="stylesheet">
<style>{CSS}</style>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace('<','\\u003c')}</script></head><body>
<header class="wrap top"><a class="logo" href="/">Second Fitting</a><a class="back" href="/#shop">← All pieces</a></header>
<main class="wrap pd"><div class="gal"><div class="slides" id="s">{''.join(f'<img src="/{e(u)}" alt="{e(title)} photo {k+1}"' + (' loading="lazy"' if k else '') + '>' for k,u in enumerate(o.get('ph') or [o['img']]))}</div>{'<div class="thumbs">' + ''.join(f'<button data-i="{k}"><img src="/{e(u)}" alt="" loading="lazy"></button>' for k,u in enumerate(o.get('ph'))) + '</div>' if len(o.get('ph') or [])>1 else ''}</div>
<div><div class="br">{e(o['b'] or o['cat'])}</div><h1>{e(o['n'])}</h1><div class="price">{usd(o['p'])}{retail}</div>
<dl>{''.join(f'<dt>{e(a)}</dt><dd>{e(b)}</dd>' for a,b in rows)}</dl>
<a class="buy" href="{e(mail)}">Ask to buy</a>
<p class="note">One of one. Email {EMAIL} or DM <a href="https://www.instagram.com/secondfitting.la/" style="color:inherit">@secondfitting.la</a> with item {o['id']}; you'll get a card or PayPal payment link.</p></div></main>
<script>{{const s=document.getElementById("s");if(s)for(const b of document.querySelectorAll(".thumbs button"))b.addEventListener("click",()=>s.scrollTo({{left:+b.dataset.i*s.clientWidth,behavior:"smooth"}}))}}</script>
<footer class="wrap">© Second Fitting · Los Angeles · {EMAIL}</footer></body></html>"""
    open(os.path.join(pub, "p", o['slug'] + ".html"), "w").write(page)

# sitemap + robots
today = date.today().isoformat()
urls = [f"{SITE}/"] + [f"{SITE}/p/{o['slug']}.html" for o in items]
open(os.path.join(pub, "sitemap.xml"), "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    "".join(f"<url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n" for u in urls) + "</urlset>\n")
open(os.path.join(pub, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")

# Merchant Center feed (RSS 2.0)
CATS = {"Shoes": "187", "Accessories": "167"}
os.makedirs(os.path.join(pub, "feed"), exist_ok=True)
def x(s): return html.escape(str(s), quote=False)
out = ['<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:g="http://base.google.com/ns/1.0"><channel>\n<title>Second Fitting</title><link>' + SITE + '</link><description>Pre-owned and unworn luxury menswear</description>\n']
for o in items:
    title = f"{o['b'] or ''} {o['n']}".strip()
    if o['s']: title += f", Size {o['s']}"
    desc = f"{o['t']}. Condition: {o['c']}." + (f" Original retail {usd(o['r'])}." if o.get('r') else "") + " One of one, ships tracked from Los Angeles."
    out.append("<item>" + "".join([
        f"<g:id>{o['id']}</g:id>", f"<title>{x(title[:150])}</title>", f"<description>{x(desc)}</description>",
        f"<link>{SITE}/p/{o['slug']}.html</link>", f"<g:image_link>{SITE}/ig/p/{o['id']}.jpg</g:image_link>",
        *[f"<g:additional_image_link>{SITE}/{u}</g:additional_image_link>" for u in (o.get('ph') or [])[1:11]],
        "<g:availability>in_stock</g:availability>", f"<g:price>{o['p']:.2f} USD</g:price>",
        f"<g:condition>{'new' if o['c'].lower().startswith('new') else 'used'}</g:condition>",
        f"<g:brand>{x(o['b'] or 'Second Fitting')}</g:brand>", "<g:identifier_exists>no</g:identifier_exists>",
        f"<g:google_product_category>{CATS.get(o['cat'], '1604')}</g:google_product_category>",
        f"<g:product_type>Menswear &gt; {x(o['cat'])}</g:product_type>",
        "<g:gender>male</g:gender>", "<g:age_group>adult</g:age_group>",
        f"<g:color>{x(o['col'])}</g:color>" if o.get('col') else "",
        f"<g:size>{x(o['s'])}</g:size>" if o['s'] else "",
    ]) + "</item>\n")
out.append("</channel></rss>\n")
open(os.path.join(pub, "feed", "products.xml"), "w").write("".join(out))
print(f"built {len(items)} pieces")
