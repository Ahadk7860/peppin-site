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
