# Peppin site

Marketing site for **Peppin** — a text-first AI GLP-1 companion and tracker.

Live: https://peppin.ai

## Structure

- `public/index.html` — the entire site, a single self-contained page (React is bundled inline; no runtime CDN dependency)
- `vercel.json` — static config, clean URLs and security headers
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
live in Cloudflare, not Vercel:

| Type  | Name | Value                  | Proxy    |
|-------|------|------------------------|----------|
| A     | `@`  | `76.76.21.21`          | DNS only |
| CNAME | `www`| `cname.vercel-dns.com` | DNS only |

Records must stay **grey-clouded** (DNS only). With Cloudflare's proxy enabled,
Vercel cannot complete its TLS challenge and certificate renewal fails.
