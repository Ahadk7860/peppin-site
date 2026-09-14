# Peppin site

Marketing site for **Peppin** — a text-first AI health companion.

Live: https://peppin.ai

## Four audience routes, one deployment

Four targeted marketing entry points for the same product. They are deliberately
**walled off from each other**: no audience selector, no cross-links, and every nav
item is a same-page anchor so a visitor never leaves the experience they landed in.
The segmentation is invisible to visitors — it exists for ads, SEO and campaigns.

| Route   | File         | Audience            | H1 |
|---------|--------------|---------------------|----|
| `/`     | `index.html` | Core / general health | Healthier habits, just a text away. |
| `/glp`  | `glp.html`   | GLP-1               | Your GLP‑1 companion, just a text away. |
| `/busy` | `busy.html`  | Busy professionals  | Too busy to track your health? Just text Peppin. |
| `/moms` | `moms.html`  | Moms                | You remember everything for everyone. |

`glp.html` is the visual and structural source of truth; the other three derive from
it. Identical across all four: typography, colour, spacing, section order, phone
geometry, the conversation engine and every interaction. Different per route: copy,
phone conversations, dashboard contents, memory cards, insights and FAQ.

### These are compiled outputs

Each file is a self-contained ~3.3MB bundle with React, webfonts and all 27 images
inlined. **Do not hand-edit the page bodies** — edit the `.dc.html` sources and
re-bundle. The only hand-maintained part of each file is the metadata block injected
after `<title>` and the small re-assert script before `</body>` (see below).

### Metadata

Each route carries its own canonical, description, Open Graph and Twitter tags.
The bundle rebuilds `<head>` at boot and drops static tags, so each page also
re-asserts them after init — this is why the tags appear twice. The served HTML and
the rendered DOM therefore agree, which matters because crawlers check both.

Canonicals are self-referencing by design. Do **not** point the audience routes at
`/` — they are intentionally distinct indexable landing pages, and all four are in
`sitemap.xml`.

## Structure

- `public/*.html` — the four audience pages
- `public/sitemap.xml`, `public/robots.txt`
- `vercel.json` — static config; `cleanUrls` is what drops the `.html` extension
- `peppin.ai.zone` — BIND zone file for the Cloudflare DNS records
- `preview-server.js` — tiny local static server for previewing; not deployed

## Local preview

```bash
node preview-server.js   # http://localhost:4321
```

## Deploy

Hosted on Vercel (project `peppin`). Production deploys from this directory:

```bash
vercel deploy --prod
```

## DNS

`peppin.ai` is registered externally and uses Cloudflare nameservers, so DNS records
live in Cloudflare, not Vercel or Railway.

| Type  | Name                  | Value                                | Proxy    |
|-------|-----------------------|--------------------------------------|----------|
| A     | `@`                   | `76.76.21.21`                        | DNS only |
| CNAME | `www`                 | `cname.vercel-dns.com`               | DNS only |
| CNAME | `app`                 | `zwyw870p.up.railway.app`            | Proxied  |
| TXT   | `_railway-verify.app` | `railway-verify=e752ad98…`           | DNS only |

**The apex and `www` must stay grey-clouded (DNS only).** With Cloudflare's proxy
enabled, Vercel cannot complete its TLS challenge and certificate renewal fails.

**`app` is a different host and a different rule.** It points at Railway, not Vercel,
and serves the Peppin application — not this site. It is currently proxied (orange
cloud), which works, but it means Cloudflare terminates TLS with its own edge
certificate rather than Railway issuing one. Cloudflare's SSL/TLS mode must therefore
be **Full (strict)**: on "Flexible" the Cloudflare-to-Railway hop is unencrypted, and
the dashboard session cookie would cross it in clear text.

`app.peppin.ai` is the host in every dashboard link Peppin texts a user. It is set by
`PEPPIN_PUBLIC_URL` on the Railway service. Changing it breaks links already sent.

## Build, SEO and publishing

The site is built locally, then deployed:

```bash
(cd tools && npm install)   # first time only; jsdom, build-time only
python3 build-site.py       # builds, prerenders, writes sitemap/robots, validates
vercel deploy --prod
```

`build-site.py` exits non-zero if SEO validation fails. Do not deploy a failed build.

**How SEO works here**

- `seo.py` holds `ROUTES`, the single registry. Every `public/*.html` must be registered with an
  explicit `index` decision; an unregistered page fails the build.
- Heads for generated and content pages are written from the registry: title, description,
  canonical, robots, Open Graph, Twitter, icons, and JSON-LD (WebSite + Organization on `/`).
- `tools/prerender.mjs` runs each client-rendered page's own scripts in jsdom and writes the
  result into the HTML, so crawlers get real text, headings and links without running JS.
- `sitemap.xml` lists exactly the indexable routes (with `lastmod` from git); `robots.txt` allows
  everything and points at the sitemap. Noindex pages stay crawlable so Google can see the noindex.
- Validation fails on: unregistered pages, title/canonical/robots mismatches, missing description
  or og:image or favicon, duplicate titles/descriptions, anything other than one `<h1>` on an
  indexable prerendered page, and sitemap/index disagreements.

**Adding an SEO page** (e.g. `/finch-alternative`)

1. Create `content/finch-alternative.py` exporting `PAGE` (copy `content/science.py`). Write it for
   the searcher's real question; use descriptive links like `[how Peppin's check-ins work](/support)`.
2. Link to it from at least two existing pages.
3. `python3 build-site.py` — it registers the route, adds it to the sitemap and validates it.
4. Deploy, then in Search Console: URL Inspection → Test live URL → Request indexing.
