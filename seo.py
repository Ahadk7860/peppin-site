"""
The single source of truth for search on peppin.ai.

Every HTML file under public/ must be registered in ROUTES (or discovered from content/). The
build then:

  - writes each generated page's <head> from its Route (title, description, canonical, robots,
    Open Graph, Twitter, icons, structured data)
  - writes sitemap.xml from the indexable routes and robots.txt
  - generates the favicon, touch icons, logo and share image
  - VALIDATES every page and exits non-zero on anything that would hurt indexing

Adding a page therefore means adding a Route. Forgetting the title, the description, the canonical
or the index decision fails the build instead of shipping quietly.
"""
import html
import io
import json
import os
import re
import subprocess
from dataclasses import dataclass, field
from typing import Optional

HERE = os.path.dirname(os.path.abspath(__file__))
PUBLIC = os.path.join(HERE, "public")

SITE = "https://peppin.ai"
BRAND = "Peppin"
ALT_BRAND = "Peppin.ai"
POSITIONING = "Habit tracker and accountability companion"
SUPPORT_EMAIL = "team@peppin.ai"

OG_IMAGE = "/og/peppin.png"
OG_IMAGE_W, OG_IMAGE_H = 1200, 630
OG_IMAGE_ALT = "Peppin the penguin in a sweater, standing in a cosy room"
LOGO = "/logo.png"


@dataclass
class Route:
    path: str                    # "/", "/support"
    file: str                    # file under public/
    title: str
    description: str
    index: bool                  # the explicit indexing decision; there is no default
    kind: str                    # "generated" (head written by the build), "content", or "static"
    reason: str = ""             # required when index is False
    prerendered: bool = True     # False only where no source exists to prerender from
    sources: list = field(default_factory=list)  # files whose history dates <lastmod>
    jsonld: Optional[list] = None
    og_type: str = "website"


# --------------------------------------------------------------------------- the registry
ROUTES = [
    Route("/", "index.html",
          "Peppin — Habit Tracker with an Accountability Companion",
          "Peppin is a habit tracker that checks in, keeps you accountable, and rewards "
          "consistency by growing your own companion.",
          index=True, kind="generated",
          sources=["design-src/peppin-desktop.dc.html", "design-src/peppin-mobile.dc.html"]),
    Route("/support", "support.html",
          "Peppin Support — Habits, Reminders, Billing and Data",
          "Answers to common Peppin questions about getting started, logging, reminders, "
          "billing and your data, and how to reach the Peppin team at team@peppin.ai.",
          index=True, kind="generated", sources=["design-src/peppin-support.dc.html"]),
    Route("/privacy", "privacy.html",
          "Privacy Policy — Peppin",
          "How Peppin collects, uses, shares and protects your information, including AI "
          "processing, data retention, and how to delete your data.",
          index=True, kind="generated", sources=["design-src/peppin-privacy.dc.html"]),
    Route("/terms", "terms.html",
          "Terms of Service — Peppin",
          "The terms that govern your use of Peppin, including subscriptions, reminders, AI "
          "features, health disclaimers and Apple App Store terms.",
          index=True, kind="generated", sources=["design-src/peppin-terms.dc.html"]),

    # Compiled audience bundles. Their .dc.html sources were never delivered, so they cannot be
    # prerendered from source; they stay client-rendered and are reported as such.
    Route("/glp", "glp.html",
          "Peppin — AI GLP-1 Companion & Tracker",
          "Peppin is an AI GLP-1 companion and tracker you use by text. Log shots, meals, protein, water, "
          "symptoms, activity and sleep by simply texting Peppin. Works with Zepbound, Mounjaro, Wegovy and Ozempic.",
          index=True, kind="static", prerendered=False, sources=["public/glp.html"]),
    Route("/busy", "busy.html",
          "Peppin for Busy Professionals — Healthy Habits by Text",
          "Peppin is an AI health companion you use by text — built for packed calendars. Log meals between "
          "meetings, get hydration and workout nudges that fit your day, and keep healthy habits going without "
          "another app to maintain.",
          index=True, kind="static", prerendered=False, sources=["public/busy.html"]),
    Route("/moms", "moms.html",
          "Peppin for Moms — A Health Companion That Keeps Track of You",
          "Peppin is an AI health companion you use by text. Tell Peppin your meals, water, movement, sleep "
          "and how you’re feeling. Peppin keeps track, checks in gently and helps healthy habits fit around "
          "real family life.",
          index=True, kind="static", prerendered=False, sources=["public/moms.html"]),

    Route("/facebook", "facebook.html",
          "Peppin — Just text what you ate",
          "Text Peppin what you ate, or send a photo. Peppin logs it, remembers your usual, and "
          "helps with what to eat next. No app download.",
          index=False, kind="static", reason="paid-social landing page; duplicates the homepage's job",
          sources=["public/facebook.html"]),
    Route("/try", "try.html",
          "Text Peppin",
          "Open Messages and say hi to Peppin — your health companion, just a text away.",
          index=False, kind="static", reason="thin SMS launcher for ads and social bios",
          sources=["public/try.html"]),
]


def homepage_jsonld():
    return [
        {
            "@context": "https://schema.org",
            "@type": "WebSite",
            "name": BRAND,
            "alternateName": [ALT_BRAND],
            "url": SITE + "/",
        },
        {
            "@context": "https://schema.org",
            "@type": "Organization",
            "name": BRAND,
            "alternateName": ALT_BRAND,
            "url": SITE + "/",
            "logo": SITE + LOGO,
            "description": POSITIONING + ".",
            # sameAs is deliberately absent: no official social profile URLs were provided, and
            # listing accounts that do not exist is worse than listing none.
            "contactPoint": {
                "@type": "ContactPoint",
                "contactType": "customer support",
                "email": SUPPORT_EMAIL,
                "url": SITE + "/support",
            },
        },
    ]


ROUTES[0].jsonld = homepage_jsonld()


# --------------------------------------------------------------------------- head
ICONS = (
    '<link rel="icon" href="/favicon.ico" sizes="48x48">\n'
    '<link rel="icon" type="image/png" sizes="192x192" href="/icon-192.png">\n'
    '<link rel="apple-touch-icon" href="/apple-touch-icon.png">\n'
    '<meta name="theme-color" content="#F6F4F1">\n'
)

# Vercel Web Analytics for this static site. The Vercel project has Web Analytics enabled, and
# Vercel serves this first-party route after deployment. Keep it in the shared head so generated,
# content, and hand-written static pages all report page views without a framework runtime.
VERCEL_ANALYTICS = '<script defer src="/_vercel/insights/script.js"></script>\n'


def esc(s):
    return html.escape(s, quote=True)


def head_tags(r: Route) -> str:
    url = SITE + r.path
    robots = ("index, follow, max-image-preview:large" if r.index else "noindex, follow")
    out = [
        "<title>%s</title>" % esc(r.title),
        '<meta name="description" content="%s">' % esc(r.description),
        '<link rel="canonical" href="%s">' % url,
        '<meta name="robots" content="%s">' % robots,
        '<meta property="og:type" content="%s">' % r.og_type,
        '<meta property="og:site_name" content="%s">' % BRAND,
        '<meta property="og:url" content="%s">' % url,
        '<meta property="og:title" content="%s">' % esc(r.title),
        '<meta property="og:description" content="%s">' % esc(r.description),
        '<meta property="og:image" content="%s%s">' % (SITE, OG_IMAGE),
        '<meta property="og:image:width" content="%d">' % OG_IMAGE_W,
        '<meta property="og:image:height" content="%d">' % OG_IMAGE_H,
        '<meta property="og:image:alt" content="%s">' % esc(OG_IMAGE_ALT),
        '<meta name="twitter:card" content="summary_large_image">',
        '<meta name="twitter:title" content="%s">' % esc(r.title),
        '<meta name="twitter:description" content="%s">' % esc(r.description),
        '<meta name="twitter:image" content="%s%s">' % (SITE, OG_IMAGE),
    ]
    s = "\n".join(out) + "\n" + ICONS + VERCEL_ANALYTICS
    for block in (r.jsonld or []):
        s += '<script type="application/ld+json">%s</script>\n' % json.dumps(block, ensure_ascii=False)
    return s


def route_for(path):
    for r in ROUTES:
        if r.path == path:
            return r
    raise KeyError(path)


# Static pages keep their own hand-written heads, but every page should share the icons and the
# share image. Inserted once, between markers, so re-running the build is idempotent.
STATIC_MARK_A, STATIC_MARK_B = "<!-- seo:shared -->", "<!-- /seo:shared -->"


def patch_static_head(r: Route):
    p = os.path.join(PUBLIC, r.file)
    s = io.open(p, encoding="utf-8").read()
    s = re.sub(re.escape(STATIC_MARK_A) + r"[\s\S]*?" + re.escape(STATIC_MARK_B) + r"\n?", "", s)
    extra = ICONS + VERCEL_ANALYTICS
    if 'property="og:image"' not in s:
        extra += '<meta property="og:image" content="%s%s">\n' % (SITE, OG_IMAGE)
        extra += '<meta property="og:image:width" content="%d">\n' % OG_IMAGE_W
        extra += '<meta property="og:image:height" content="%d">\n' % OG_IMAGE_H
    if 'name="twitter:image"' not in s:
        extra += '<meta name="twitter:image" content="%s%s">\n' % (SITE, OG_IMAGE)
    block = STATIC_MARK_A + "\n" + extra + STATIC_MARK_B + "\n"
    i = s.index("</title>") + len("</title>")
    s = s[:i] + "\n" + block + s[i:].lstrip("\n")
    io.open(p, "w", encoding="utf-8").write(s)


# --------------------------------------------------------------------------- brand assets
def build_brand_assets():
    from PIL import Image, ImageFilter

    logo = Image.open(os.path.join(PUBLIC, "assets/peppin/logo.webp")).convert("RGBA")
    # Google shows the favicon in results: square, a multiple of 48px, crawlable.
    logo.save(os.path.join(PUBLIC, "favicon.ico"), sizes=[(16, 16), (32, 32), (48, 48)])
    logo.resize((192, 192), Image.LANCZOS).save(os.path.join(PUBLIC, "icon-192.png"), optimize=True)
    logo.resize((512, 512), Image.LANCZOS).save(os.path.join(PUBLIC, "icon-512.png"), optimize=True)
    # iOS masks the corners itself and expects an opaque square.
    logo.convert("RGB").resize((180, 180), Image.LANCZOS).save(os.path.join(PUBLIC, "apple-touch-icon.png"), optimize=True)
    # Organization logo for structured data: PNG, well above Google's 112px minimum.
    logo.convert("RGB").resize((512, 512), Image.LANCZOS).save(os.path.join(PUBLIC, "logo.png"), optimize=True)

    # Share image. The site's own art only — no text baked in, because the page title is shown
    # beside it on every platform and there is no licensed brand font available to render with.
    W, H = OG_IMAGE_W, OG_IMAGE_H
    bg = Image.open(os.path.join(PUBLIC, "assets/bg/cosy-corner.webp")).convert("RGB")
    scale = max(W / bg.width, H / bg.height)
    bg = bg.resize((int(bg.width * scale), int(bg.height * scale)), Image.LANCZOS)
    top = int((bg.height - H) * 0.55)
    left = (bg.width - W) // 2
    canvas = bg.crop((left, top, left + W, top + H))
    peng = Image.open(os.path.join(PUBLIC, "assets/peppin/hero/stage-6-sweater.webp")).convert("RGBA")
    ph = int(H * 0.86)
    peng = peng.resize((ph, ph), Image.LANCZOS)
    shadow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    canvas = canvas.convert("RGBA")
    canvas.alpha_composite(peng, ((W - ph) // 2, H - ph + int(ph * 0.02)))
    os.makedirs(os.path.join(PUBLIC, "og"), exist_ok=True)
    canvas.convert("RGB").save(os.path.join(PUBLIC, OG_IMAGE.lstrip("/")), optimize=True)


# --------------------------------------------------------------------------- sitemap + robots
def lastmod(sources):
    """Date of the most recent commit touching any source. Omitted rather than guessed."""
    if not sources:
        return None
    try:
        out = subprocess.run(["git", "log", "-1", "--format=%cs", "--"] + sources,
                             cwd=HERE, capture_output=True, text=True, timeout=20).stdout.strip()
        return out or None
    except Exception:
        return None


def write_sitemap_and_robots():
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for r in ROUTES:
        if not r.index:
            continue
        lm = lastmod(r.sources)
        lines.append("  <url><loc>%s%s</loc>%s</url>" % (SITE, r.path, ("<lastmod>%s</lastmod>" % lm) if lm else ""))
    lines.append("</urlset>")
    io.open(os.path.join(PUBLIC, "sitemap.xml"), "w", encoding="utf-8").write("\n".join(lines) + "\n")

    # Nothing on this host is private: the app and its dashboards live on app.peppin.ai. Noindex
    # pages are left crawlable on purpose — Google has to fetch a page to see its noindex.
    io.open(os.path.join(PUBLIC, "robots.txt"), "w", encoding="utf-8").write(
        "User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n" % SITE)


# --------------------------------------------------------------------------- validation
def _visible_body(s):
    body = s[s.find("<body"):] if "<body" in s else s
    body = re.sub(r"<script[\s\S]*?</script>", "", body)
    body = re.sub(r"<style[\s\S]*?</style>", "", body)
    body = re.sub(r"<template[\s\S]*?</template>", "", body)
    return body


def _head(s):
    return s[: s.find("</head>")] if "</head>" in s else s


def _meta(head, attr, name):
    m = re.search(r'<meta\s+%s="%s"\s+content="([^"]*)"' % (attr, re.escape(name)), head)
    return html.unescape(m.group(1)) if m else None


def audit():
    """Returns (rows, errors, warnings) for every public route."""
    errors, warnings, rows = [], [], []
    registered = {r.file for r in ROUTES}

    for f in sorted(os.listdir(PUBLIC)):
        if f.endswith(".html") and f not in registered:
            errors.append("public/%s is not registered in seo.ROUTES — every page needs an explicit index decision" % f)

    titles, descs, inbound = {}, {}, {r.path: set() for r in ROUTES}
    parsed = {}
    for r in ROUTES:
        p = os.path.join(PUBLIC, r.file)
        if not os.path.exists(p):
            errors.append("%s: file public/%s missing" % (r.path, r.file))
            continue
        s = io.open(p, encoding="utf-8").read()
        parsed[r.path] = s
        for a in re.findall(r'<a\s[^>]*href="(/[^"#?]*)', _visible_body(s)):
            target = a.rstrip("/") or "/"
            if target in inbound and target != r.path:
                inbound[target].add(r.path)

    for r in ROUTES:
        s = parsed.get(r.path)
        if s is None:
            continue
        head, body = _head(s), _visible_body(s)
        title = re.search(r"<title>([^<]*)</title>", head)
        title = html.unescape(title.group(1)) if title else None
        canon = re.search(r'<link rel="canonical" href="([^"]+)"', head)
        canon = canon.group(1) if canon else None
        robots = _meta(head, "name", "robots") or ""
        desc = _meta(head, "name", "description")
        h1s = len(re.findall(r"<h1[\s>]", body))
        text_len = len(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body)).strip())
        has_ld = "application/ld+json" in head

        tag = r.path
        if not r.title or not r.description:
            errors.append("%s: registry title/description empty" % tag)
        if not r.index and not r.reason:
            errors.append("%s: noindex routes must state a reason" % tag)
        if title != r.title:
            errors.append("%s: <title> %r does not match registry %r" % (tag, title, r.title))
        if canon != SITE + r.path:
            errors.append("%s: canonical %r should be %r" % (tag, canon, SITE + r.path))
        if r.index and "noindex" in robots:
            errors.append("%s: indexable route carries noindex" % tag)
        if not r.index and "noindex" not in robots:
            errors.append("%s: route is registered noindex but the page does not say so" % tag)
        if not desc:
            errors.append("%s: no meta description" % tag)
        elif desc != r.description:
            errors.append("%s: served description does not match the registry" % tag)
        if not _meta(head, "property", "og:image"):
            errors.append("%s: no og:image" % tag)
        if 'rel="icon"' not in head:
            errors.append("%s: no favicon link" % tag)
        if head.count(VERCEL_ANALYTICS.strip()) != 1:
            errors.append("%s: expected exactly one Vercel Analytics script" % tag)
        if r.prerendered and r.index:
            # Only indexable pages have to stand on their own for a crawler. A noindex launcher
            # being thin is the point of it, not a defect.
            if h1s != 1:
                errors.append("%s: expected exactly one <h1> in the served HTML, found %d" % (tag, h1s))
            if text_len < 300:
                errors.append("%s: served HTML has almost no text (%d chars) — not prerendered?" % (tag, text_len))
        if not r.prerendered:
            warnings.append("%s: client-rendered only — no crawlable text in the initial HTML" % tag)
        if r.index:
            if len(r.title) > 65:
                warnings.append("%s: title is %d chars; Google may truncate past ~60" % (tag, len(r.title)))
            if not (50 <= len(r.description) <= 170):
                warnings.append("%s: description is %d chars" % (tag, len(r.description)))
            titles.setdefault(r.title, []).append(tag)
            descs.setdefault(r.description, []).append(tag)
            if r.path != "/" and not inbound[r.path]:
                warnings.append("%s: indexable but no other page links to it" % tag)

        rows.append({
            "url": SITE + r.path, "index": r.index, "title": title, "description": desc,
            "canonical": canon, "h1": h1s, "sitemap": r.index, "prerendered": r.prerendered and h1s == 1,
            "inbound": sorted(inbound[r.path]), "jsonld": has_ld, "reason": r.reason,
        })

    for t, paths in titles.items():
        if len(paths) > 1:
            errors.append("duplicate title on %s: %r" % (", ".join(paths), t))
    for d, paths in descs.items():
        if len(paths) > 1:
            errors.append("duplicate description on %s" % ", ".join(paths))

    sm = io.open(os.path.join(PUBLIC, "sitemap.xml"), encoding="utf-8").read()
    locs = set(re.findall(r"<loc>([^<]+)</loc>", sm))
    for r in ROUTES:
        if r.index and SITE + r.path not in locs:
            errors.append("%s: indexable but missing from sitemap.xml" % r.path)
        if not r.index and SITE + r.path in locs:
            errors.append("%s: noindex page listed in sitemap.xml" % r.path)
    return rows, errors, warnings
