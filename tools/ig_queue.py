#!/usr/bin/env python3
"""Instagram daily-post queue for @secondfitting.la.

  python3 tools/ig_queue.py next          -> JSON for the next post (image_url, caption, alt_text, id), or {"done": true}
  python3 tools/ig_queue.py mark ID MEDIA -> record a published post in data/ig_posted.json
  python3 tools/ig_queue.py preview N     -> the next N posts

Sold pieces are skipped automatically: anything no longer in data/items.json is never posted.
"""
import json, os, re, sys
from collections import OrderedDict
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://thesecondfitting.com"
items = {o["id"]: o for o in json.load(open(os.path.join(ROOT, "data/items.json")))}
order = json.load(open(os.path.join(ROOT, "data/ig_order.json")))
pp = os.path.join(ROOT, "data/ig_posted.json")
posted = json.load(open(pp)) if os.path.exists(pp) else {}

def usd(n): return "${:,.2f}".format(n).replace(".00", "")
def tag(s): return "#" + re.sub(r"[^a-z0-9]", "", s.lower())
CATTAG = {"Outerwear": "#mensjacket", "Knitwear": "#knitwear", "Shirts": "#mensshirts", "Trousers": "#menstrousers",
          "Tailoring": "#tailoring", "Shoes": "#mensshoes", "Accessories": "#mensaccessories"}

def clean(n):
    n = re.sub(r"\b(IT\s?\d{2}(\.5)?|US\s?-?\s?(XXL|XL|L/XL|M/L|L|M|S|X-Large|Large|Medium|Small|\d{1,2}(\.5)?)|Size\s+\S+|\d{2}[RLS]|\d{2}x\d{2}|XXXL|XXL|XL|L/XL|M/L|Large|Medium|Small|Med|GRAIL|RARE|NEW( w(ith)? (Tags|Box))?|New with (Tags|Box)|New W Tags|NWB)\b", "", n, flags=re.I)
    n = re.sub(r"[*()]+", "", n)
    return re.sub(r"\s{2,}", " ", n).strip(" -/,")

def cond(c):
    if " · " in c:
        a, b = c.split(" · ", 1)
        return f"{a}, {b.lower()} condition"
    return c

def caption(o):
    title = f"{o['b']} {clean(o['n'])}".strip() if o["b"] else clean(o["n"])
    price = f"Retail {usd(o['r'])}; ours {usd(o['p'])}." if o.get("r") else f"{usd(o['p'])}."
    size = f"Size {o['s']} · " if o["s"] else ""
    tags = " ".join(t for t in [tag(o["b"]) if o["b"] else "", CATTAG.get(o["cat"], ""), "#menswear", "#quietluxury", "#secondfitting"] if t)
    return (f"{title}. {price}\n\n{size}{cond(o['c'])}.\n\n"
            f"One of one. DM or email hello@thesecondfitting.com to buy. Ships tracked from LA.\n"
            f"Full rail: link in bio.\n\n{tags}")

def upcoming():
    for i in order:
        if i in items and i not in posted:
            o = items[i]
            yield {"id": i, "image_url": f"{SITE}/ig/p/{i}.jpg", "caption": caption(o),
                   "alt_text": (f"{o['b']} {o['n']}".strip())[:200]}

cmd = sys.argv[1] if len(sys.argv) > 1 else "next"
if cmd == "next":
    print(json.dumps(next(upcoming(), {"done": True}), ensure_ascii=False))
elif cmd == "preview":
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 7
    print(json.dumps([p for _, p in zip(range(n), upcoming())], ensure_ascii=False, indent=1))
elif cmd == "mark":
    posted[sys.argv[2]] = sys.argv[3]
    json.dump(posted, open(pp, "w"), indent=1)
    print("marked", sys.argv[2])
