"""
Static content pages: /science today; comparison pages and articles later.

Each page is a module in content/ exporting PAGE = {"seo": {...}, "h1": ..., "blocks": [...]}.
The build discovers them, registers a Route (so the sitemap and validation pick them up with no
manual step), and renders plain HTML — no JavaScript needed to read a word of it.

The chrome is copied from the design system's own legal/support pages (Instrument Sans, the
1140px shell, the 48px H1, 18px/1.65 body in #3D3648, hairline section rules, the shared footer),
so a content page reads as part of the site rather than a blog bolted onto it.

Inline link syntax inside any text: [anchor text](/path) — use descriptive anchors, not "click here".
"""
import html
import importlib.util
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
CONTENT_DIR = os.path.join(HERE, "content")

SMS_NUMBER = "+12135398443"
SMS_BODY = "wait a health companion that logs and grows with me?"

LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")


def inline(text):
    """Escapes text, then turns [anchor](href) into links styled like the support page's."""
    out, last = [], 0
    for m in LINK.finditer(text):
        out.append(html.escape(text[last:m.start()], quote=False))
        out.append('<a href="%s" style="color:#5D4BC7;font-weight:600;text-decoration:underline;'
                   'text-underline-offset:2px">%s</a>' % (html.escape(m.group(2)), html.escape(m.group(1), quote=False)))
        last = m.end()
    out.append(html.escape(text[last:], quote=False))
    return "".join(out)


P_STYLE = "font-size:18px;font-weight:400;line-height:1.65;color:#3D3648;margin:16px 0 0;text-wrap:pretty"


def block_html(b):
    kind = b[0]
    if kind == "p":
        return '<p style="%s">%s</p>' % (P_STYLE, inline(b[1]))
    if kind == "h3":
        return '<h3 style="font-size:18px;font-weight:600;line-height:1.3;color:#2B2434;margin:24px 0 0">%s</h3>' % inline(b[1])
    if kind == "ul":
        items = "".join('<li style="font-size:18px;font-weight:400;line-height:1.6;color:#3D3648;text-wrap:pretty">%s</li>' % inline(i) for i in b[1])
        return '<ul style="margin:14px 0 0;padding-left:22px;display:flex;flex-direction:column;gap:7px">%s</ul>' % items
    if kind == "evidence":
        # label, finding, citation
        return ('<div style="background:#FFFFFF;border:1px solid rgba(43,36,52,0.07);border-radius:16px;padding:16px 18px;margin-top:16px">'
                '<div style="font-size:12px;font-weight:600;letter-spacing:0.07em;text-transform:uppercase;color:#5D4BC7">%s</div>'
                '<p style="font-size:17px;font-weight:400;line-height:1.6;color:#2B2434;margin:8px 0 0;text-wrap:pretty">%s</p>'
                '<p style="font-size:15px;font-weight:400;line-height:1.5;color:#5F5770;margin:8px 0 0;text-wrap:pretty">%s</p>'
                '</div>') % (html.escape(b[1]), inline(b[2]), inline(b[3]))
    if kind == "peppin":
        # how the product applies the finding
        return ('<div style="background:#F1EEFB;border:1px solid rgba(93,75,199,0.18);border-radius:16px;padding:16px 18px;margin-top:14px">'
                '<div style="font-size:15px;font-weight:600;line-height:1.3;color:#3F3280">How Peppin uses this</div>'
                '<p style="font-size:17px;font-weight:400;line-height:1.6;color:#3D3648;margin:8px 0 0;text-wrap:pretty">%s</p>'
                '</div>') % inline(b[1])
    if kind == "refs":
        items = "".join('<li style="font-size:16px;font-weight:400;line-height:1.55;color:#3D3648;text-wrap:pretty">%s</li>' % inline(i) for i in b[1])
        return '<ol style="margin:14px 0 0;padding-left:22px;display:flex;flex-direction:column;gap:9px">%s</ol>' % items
    raise ValueError("unknown content block %r" % kind)


NAV = """<nav style="box-sizing:border-box;border-bottom:1px solid rgba(43,36,52,0.06);background:#F6F4F1">
    <div style="box-sizing:border-box;max-width:1140px;margin:0 auto;padding:14px 22px;display:flex;align-items:center;justify-content:space-between;gap:16px">
      <a href="/" style="display:flex;align-items:center;gap:9px;min-width:0;text-decoration:none">
        <img src="/assets/peppin/logo.webp" alt="Peppin" width="34" height="34" style="width:34px;height:34px;border-radius:50%;object-fit:cover;display:block;flex:none">
        <span style="font-size:20px;font-weight:700;letter-spacing:-0.02em;color:#2B2434">Peppin</span>
      </a>
      <div style="display:flex;align-items:center;gap:18px">
        <a href="/support" class="c-navlink" style="font-size:15px;font-weight:500;color:#5F5770;text-decoration:none">Support</a>
        <a href="#" data-sms="1" style="font:700 15px/1 'Instrument Sans',sans-serif;color:#fff;background:#5D4BC7;padding:0 16px;min-height:44px;display:inline-flex;align-items:center;box-sizing:border-box;border-radius:13px;white-space:nowrap;box-shadow:0 6px 16px rgba(93,75,199,0.24);text-decoration:none">Meet Peppin</a>
      </div>
    </div>
  </nav>"""

MUTED = "font-size:13px;font-weight:400;line-height:1.5;color:#5F5770"

FOOTER = """<footer style="box-sizing:border-box;border-top:1px solid rgba(43,36,52,0.08)">
    <div style="box-sizing:border-box;max-width:1140px;margin:0 auto;padding:22px 22px 12px;display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:14px">
      <div style="display:flex;align-items:center;gap:9px">
        <img src="/assets/peppin/logo.webp" alt="" width="26" height="26" loading="lazy" style="width:26px;height:26px;border-radius:50%%;object-fit:cover;display:block;flex:none">
        <span style="font-size:15px;font-weight:600;color:#2B2434">Peppin</span>
      </div>
      <div style="display:flex;flex-wrap:wrap;align-items:center;gap:8px 16px">
        <a href="/science" style="font-size:15px;font-weight:500;color:#5F5770;text-decoration:none">Science</a>
        <a href="/support" style="font-size:15px;font-weight:500;color:#5F5770;text-decoration:none">Support</a>
        <a href="/privacy" style="font-size:15px;font-weight:500;color:#5F5770;text-decoration:none">Privacy</a>
        <a href="/terms" style="font-size:15px;font-weight:500;color:#5F5770;text-decoration:none">Terms</a>
        <a href="mailto:team@peppin.ai" style="font-size:15px;font-weight:500;color:#5F5770;text-decoration:none">team@peppin.ai</a>
      </div>
    </div>
    <div style="box-sizing:border-box;max-width:1140px;margin:0 auto;padding:0 22px calc(22px + env(safe-area-inset-bottom));display:flex;flex-wrap:wrap;gap:4px 14px">
      <span style="%s">Copyright © 2026 Peppin</span>
      <span style="%s">Owned by Enterprise Strategy Solutions</span>
    </div>
  </footer>""" % (MUTED, MUTED)

# The iOS form of the deeplink is written into the HTML; Android needs ?body= or the prefilled
# text is silently dropped, so it is corrected in the browser.
SMS_SCRIPT = """<script>
(function(){
  // "(via <route>)" on the end of the first text says which page sent it; Peppin drops the tag.
  var code = (location.pathname.replace(/^\/+|\/+$/g, "") || "site").replace(/[^a-z0-9]/gi, "").toLowerCase().slice(0, 8) || "site";
  var ios = "sms:%s&body=" + encodeURIComponent(%r + " (via " + code + ")");
  var href = /Android/i.test(navigator.userAgent) ? ios.replace("&body=", "?body=") : ios;
  var links = document.querySelectorAll('[data-sms]');
  for (var i = 0; i < links.length; i++) {
    links[i].setAttribute("href", href);
    links[i].addEventListener("click", function(){
      try { if (window.fbq) window.fbq("trackCustom", "cta_text_peppin_click", { route: location.pathname }); } catch (e) {}
    });
  }
})();
</script>""" % (SMS_NUMBER, SMS_BODY)


def render(page):
    ios_sms = "sms:%s&amp;body=%s" % (SMS_NUMBER, SMS_BODY.replace(" ", "%20").replace("?", "%3F"))
    sections = []
    for sec in page["sections"]:
        body = "".join(block_html(b) for b in sec["blocks"])
        sections.append(
            '<section id="%s" style="box-sizing:border-box;padding-top:clamp(22px,3vw,32px);margin-top:clamp(22px,3vw,32px);'
            'border-top:1px solid rgba(43,36,52,0.11);scroll-margin-top:24px">'
            '<h2 style="font-size:clamp(23px,2.6vw,30px);font-weight:600;line-height:1.2;letter-spacing:-0.015em;margin:0;text-wrap:pretty">%s</h2>%s</section>'
            % (sec["id"], html.escape(sec["title"], quote=False), body))
    lede = "".join('<p style="font-size:19px;font-weight:400;line-height:1.62;color:#3D3648;margin:18px 0 0;text-wrap:pretty">%s</p>' % inline(t)
                   for t in page["lede"])
    main = (
        '<main style="box-sizing:border-box;max-width:1140px;margin:0 auto;padding:clamp(28px,5vw,60px) 22px clamp(40px,7vw,84px)">'
        '<article style="box-sizing:border-box;max-width:760px">'
        '<div style="font-size:13px;font-weight:600;letter-spacing:0.08em;text-transform:uppercase;color:#5F5770">%s</div>'
        '<h1 style="font-size:clamp(32px,5vw,48px);font-weight:700;line-height:1.06;letter-spacing:-0.025em;margin:12px 0 0;text-wrap:balance">%s</h1>'
        '%s%s</article></main>'
    ) % (html.escape(page["eyebrow"]), html.escape(page["h1"], quote=False), lede, "".join(sections))
    body = (
        '<div style="box-sizing:border-box;background:#F6F4F1;color:#2B2434;'
        "font-family:'Instrument Sans',-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif\">\n  "
        + NAV + "\n  " + main + "\n  " + FOOTER + "\n</div>\n" + SMS_SCRIPT
    )
    return body.replace('href="#" data-sms="1"', 'href="%s" data-sms="1"' % ios_sms)


def discover():
    """Yields (slug, PAGE) for every content/<slug>.py."""
    if not os.path.isdir(CONTENT_DIR):
        return
    for name in sorted(os.listdir(CONTENT_DIR)):
        if not name.endswith(".py") or name.startswith("_"):
            continue
        spec = importlib.util.spec_from_file_location("content_" + name[:-3], os.path.join(CONTENT_DIR, name))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        yield name[:-3], mod.PAGE
