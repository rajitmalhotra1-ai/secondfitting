# Second Fitting

Site for thesecondfitting.com, served by Cloudflare Pages. `img/` holds shop photos, `ig/` holds Instagram post images.

## How it works
- `data/items.json` is the inventory. To mark a piece sold, delete its entry and run `python3 tools/build.py`, then commit. Cloudflare redeploys automatically.
- `tools/build.py` writes `public/index.html`, one page per piece in `public/p/`, `public/sitemap.xml`, `public/robots.txt` and the Google Merchant Center feed at `public/feed/products.xml`.
- `tools/ig_queue.py` gives the next Instagram post (`next`), records published posts (`mark ID MEDIA_ID`) and previews upcoming posts (`preview 7`). Posted pieces are in `data/ig_posted.json`; sold pieces are skipped automatically.
