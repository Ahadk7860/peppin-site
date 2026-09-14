#!/usr/bin/env python3
"""
Converts the design-tool handoff (.dc.html) into production pages.

The handoff files are design documents: markup plus a logic class, rendered by support.js.
support.js is 69KB of design-tool runtime and the handoff says explicitly not to ship it, so
this emits a ~110-line runtime implementing only the four constructs the markup actually uses:

    {{ expr }}                     interpolation, in text and in attribute values
    <sc-for list="{{ a }}" as="x"> repeat
    <sc-if value="{{ flag }}">     conditional
    ref="{{ fn }}" / onClick="{{ fn }}"

The logic classes are lifted verbatim from the handoff — same constants, same renderVals() —
so the rendered result matches the design files.

    python3 build-site.py
"""
import io
import os
import re
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "design-src")
OUT = os.path.join(HERE, "public")

PIXEL = (
    '<!-- Meta Pixel Code -->\n'
    "<script>!function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?"
    "n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;n.push=n;"
    "n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;"
    "s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}"
    "(window,document,'script','https://connect.facebook.net/en_US/fbevents.js'); "
    "fbq('init', '946091378537055'); fbq('track', 'PageView');</script>\n"
    '<noscript><img height="1" width="1" style="display:none" '
    'src="https://www.facebook.com/tr?id=946091378537055&ev=PageView&noscript=1" alt=""/></noscript>\n'
    '<!-- End Meta Pixel Code -->'
)

# The runtime. Deliberately small and dependency-free — the handoff asks for no framework
# and no third-party script, and that constraint is worth keeping.
RUNTIME = r"""
(function (global) {
  "use strict";

  function lookup(scope, path) {
    var parts = path.split("."), v = scope;
    for (var i = 0; i < parts.length; i++) {
      if (v === null || v === undefined) return undefined;
      v = v[parts[i]];
    }
    return v;
  }

  // {{ x }} -> value. Literal true/false appear only in the design tool's hint- attributes,
  // which are stripped before this ever runs, but they are cheap to support.
  function evalExpr(scope, expr) {
    expr = expr.trim();
    if (expr === "true") return true;
    if (expr === "false") return false;
    return lookup(scope, expr);
  }

  var HOLE = /\{\{([^}]+)\}\}/;
  var HOLE_G = /\{\{([^}]+)\}\}/g;

  function interpolate(scope, str) {
    // A lone hole returns the raw value so functions and numbers survive; mixed text stringifies.
    var only = str.match(/^\s*\{\{([^}]+)\}\}\s*$/);
    if (only) return evalExpr(scope, only[1]);
    return str.replace(HOLE_G, function (_, e) {
      var v = evalExpr(scope, e);
      return v === undefined || v === null ? "" : String(v);
    });
  }

  var EVENTS = { onclick: "click", oninput: "input", onchange: "change", onsubmit: "submit" };

  function walk(node, scope, mounted) {
    var i, child;

    if (node.nodeType === 3) { // text
      if (HOLE.test(node.nodeValue)) {
        var out = interpolate(scope, node.nodeValue);
        node.nodeValue = out === undefined || out === null ? "" : String(out);
      }
      return;
    }
    if (node.nodeType !== 1) return;

    var tag = node.tagName.toLowerCase();

    if (tag === "sc-if") {
      var keep = !!interpolate(scope, node.getAttribute("value") || "");
      var frag = document.createDocumentFragment();
      if (keep) {
        while (node.firstChild) frag.appendChild(node.firstChild);
        var kids = [].slice.call(frag.childNodes);
        node.parentNode.replaceChild(frag, node);
        for (i = 0; i < kids.length; i++) walk(kids[i], scope, mounted);
      } else {
        node.parentNode.removeChild(node);
      }
      return;
    }

    if (tag === "sc-for") {
      var list = interpolate(scope, node.getAttribute("list") || "") || [];
      var alias = node.getAttribute("as") || "item";
      var outFrag = document.createDocumentFragment();
      var made = [];
      for (i = 0; i < list.length; i++) {
        var inner = Object.create(scope);
        inner[alias] = list[i];
        inner[alias + "Index"] = i;
        for (var c = 0; c < node.childNodes.length; c++) {
          var copy = node.childNodes[c].cloneNode(true);
          outFrag.appendChild(copy);
          made.push([copy, inner]);
        }
      }
      node.parentNode.replaceChild(outFrag, node);
      for (i = 0; i < made.length; i++) walk(made[i][0], made[i][1], mounted);
      return;
    }

    // attributes
    var attrs = [].slice.call(node.attributes);
    for (i = 0; i < attrs.length; i++) {
      var name = attrs[i].name, val = attrs[i].value;
      var lower = name.toLowerCase();

      if (lower.indexOf("hint-") === 0) { node.removeAttribute(name); continue; }

      if (lower === "ref") {
        var fn = interpolate(scope, val);
        node.removeAttribute(name);
        if (typeof fn === "function") fn(node);
        continue;
      }

      // Handlers are STORED on the node, not bound with addEventListener. patch() keeps existing
      // elements and copies this map across, so a re-render swaps the handler without ever
      // detaching a listener — and without leaking one per render.
      if (EVENTS[lower] && HOLE.test(val)) {
        var handler = interpolate(scope, val);
        node.removeAttribute(name);
        if (typeof handler === "function") {
          node.__dcOn = node.__dcOn || {};
          node.__dcOn[EVENTS[lower]] = handler;
        }
        continue;
      }

      // style-hover is a design-tool affordance; carried as data and applied by bind().
      if (lower === "style-hover") {
        node.removeAttribute(name);
        node.__dcHover = val;
        continue;
      }

      if (HOLE.test(val)) {
        var resolved = interpolate(scope, val);
        if (resolved === undefined || resolved === null || resolved === false) node.removeAttribute(name);
        else node.setAttribute(name, String(resolved));
      }
    }

    var kids2 = [].slice.call(node.childNodes);
    for (i = 0; i < kids2.length; i++) walk(kids2[i], scope, mounted);
  }

  function DCLogic() {}
  DCLogic.prototype.setState = function (patch) {
    var next = typeof patch === "function" ? patch(this.state) : patch;
    for (var k in next) this.state[k] = next[k];
    this._render();
  };
  DCLogic.prototype.componentDidMount = function () {};
  DCLogic.prototype.componentWillUnmount = function () {};

  // Attaches one real listener per element, dispatching to whatever __dcOn currently holds.
  function bind(root) {
    var all = root.querySelectorAll ? root.querySelectorAll("*") : [];
    for (var i = -1; i < all.length; i++) {
      var el = i === -1 ? root : all[i];
      if (el.nodeType !== 1) continue;
      // Tracked per event type, not per element: a node patch() keeps can gain a handler type on a
      // later render, and a single "already bound" flag would silently never listen for it.
      el.__dcBound = el.__dcBound || {};
      if (el.__dcOn) {
        for (var type in el.__dcOn) {
          if (el.__dcBound[type]) continue;
          el.__dcBound[type] = true;
          (function (node, t) {
            node.addEventListener(t, function (ev) {
              var h = node.__dcOn && node.__dcOn[t];
              if (h) h(ev);
            });
          })(el, type);
        }
      }
      if (el.__dcHover && !el.__dcBound.__hover) {
        el.__dcBound.__hover = true;
        // The resting style must be captured here. patch() also sets __dcBase, but a node that is
        // never patched (anything on a page that does not re-render, like the legal pages) had it
        // undefined, so mouseleave restored "" and wiped every inline style off the element.
        if (el.__dcBase === undefined) el.__dcBase = el.getAttribute("style") || "";
        (function (node) {
          node.addEventListener("mouseenter", function () {
            node.setAttribute("style", (node.__dcBase || node.getAttribute("style") || "") + ";" + node.__dcHover);
          });
          node.addEventListener("mouseleave", function () {
            node.setAttribute("style", node.__dcBase || "");
          });
        })(el);
      }
    }
  }

  // In-place reconcile. A full innerHTML swap recreated the two stacked hero <img> layers at
  // their target opacity, so the 0.9s crossfade the handoff specifies never ran — it cut hard.
  // Keeping nodes also preserves scroll, focus, and the decoded images.
  function patch(oldNode, newNode) {
    if (oldNode.nodeType !== newNode.nodeType ||
        (oldNode.nodeType === 1 && oldNode.tagName !== newNode.tagName)) {
      oldNode.parentNode.replaceChild(newNode, oldNode);
      bind(newNode);
      return;
    }
    if (oldNode.nodeType === 3) {
      if (oldNode.nodeValue !== newNode.nodeValue) oldNode.nodeValue = newNode.nodeValue;
      return;
    }
    if (oldNode.nodeType !== 1) return;

    // carry handlers and hover styling forward onto the node we are keeping
    oldNode.__dcOn = newNode.__dcOn;
    oldNode.__dcHover = newNode.__dcHover;

    var i, a = [].slice.call(oldNode.attributes), b = newNode.attributes;
    for (i = 0; i < a.length; i++) {
      if (!newNode.hasAttribute(a[i].name)) oldNode.removeAttribute(a[i].name);
    }
    for (i = 0; i < b.length; i++) {
      if (oldNode.getAttribute(b[i].name) !== b[i].value) oldNode.setAttribute(b[i].name, b[i].value);
    }
    oldNode.__dcBase = oldNode.getAttribute("style") || "";
    bind(oldNode);

    var oc = [].slice.call(oldNode.childNodes), nc = [].slice.call(newNode.childNodes);
    var n = Math.min(oc.length, nc.length);
    for (i = 0; i < n; i++) patch(oc[i], nc[i]);
    for (i = n; i < nc.length; i++) { oldNode.appendChild(nc[i]); bind(nc[i]); }
    for (i = oc.length - 1; i >= n; i--) oldNode.removeChild(oc[i]);
  }

  function mount(el, template, Klass, props) {
    var inst = new Klass();
    // The design documents declare props in data-props; renderVals() reads this.props.
    inst.props = props || {};
    if (!inst.state) inst.state = {};
    var first = true;
    inst._render = function () {
      var frag = document.createElement("div");
      frag.innerHTML = template;
      walk(frag, inst.renderVals(), true);
      if (first) {
        el.innerHTML = "";
        while (frag.firstChild) el.appendChild(frag.firstChild);
        bind(el);
        first = false;
      } else {
        patch(el, frag);
        // patch() syncs attributes too; the mount point keeps its own id.
        el.setAttribute("id", "app");
      }
    };
    inst._render();
    inst.componentDidMount();
    return inst;
  }

  global.DCLogic = DCLogic;
  global.dcMount = mount;
})(window);
"""


def read(name):
    return io.open(os.path.join(SRC, name), encoding="utf-8").read()


def extract(name):
    """Returns (markup, logic_js) from a .dc.html design document."""
    s = read(name)
    m = re.search(r"<x-dc>(.*?)</x-dc>", s, re.S)
    if not m:
        raise SystemExit("no <x-dc> in " + name)
    markup = m.group(1)
    js = re.search(r'<script type="text/x-dc"[^>]*>(.*?)</script>', s, re.S)
    if not js:
        raise SystemExit("no logic script in " + name)
    return markup.strip(), js.group(1).strip()


# ---------------------------------------------------------------- link rewriting
SMS_NUMBER = "+12135398443"
SMS_BODY = "wait a health companion that logs and grows with me?"

def rewrite(markup):
    """Design-document links -> production routes, and CTAs -> the Messages deeplink."""
    # The handoff's legal links point at design filenames.
    markup = markup.replace('href="Peppin Terms of Service V2.dc.html"', 'href="/terms"')
    markup = markup.replace('href="Peppin Privacy Policy V2.dc.html"', 'href="/privacy"')
    # Referenced from the legal pages' logo; that file is not in the drop and means "home".
    markup = markup.replace('href="Peppin.ai - Trust &amp; Social Proof V1.dc.html"', 'href="/"')
    markup = markup.replace('href="Peppin.ai - Trust & Social Proof V1.dc.html"', 'href="/"')
    # Assets are served from the site root.
    markup = markup.replace('src="assets/', 'src="/assets/')
    markup = markup.replace('href="assets/', 'href="/assets/')
    markup = re.sub(r'(img\(\s*")assets/', r"\1/assets/", markup)
    markup = markup.replace('.png"', '.webp"')
    # Every "Meet Peppin" CTA scrolled to the habit picker, which is a dead end — the design
    # ships no way to actually start. They become the Messages deeplink; the picker keeps its
    # id and still works as a section.
    markup = markup.replace('href="#pick"', 'href="#" data-sms="1"')
    markup = markup.replace('href="#m-pick"', 'href="#" data-sms="1"')
    return markup


def fix_logic(js):
    js = js.replace('"Peppin Privacy Policy V2.dc.html"', '"/privacy"')
    js = js.replace('"Peppin Terms of Service V2.dc.html"', '"/terms"')
    js = re.sub(r'("|\')assets/', r"\1/assets/", js)
    js = js.replace(".png\"", ".webp\"").replace(".png'", ".webp'")
    # The handoff's one unfilled placeholder (Terms sections 22 and 23). California matches
    # the governing law already chosen in the previous Terms of Service for this entity.
    return js.replace('[GOVERNING LAW STATE]', 'California')


PRELOAD = """<link rel="preload" as="image" href="/assets/peppin/stage-4/beanie.webp">
<link rel="preload" as="image" href="/assets/bg/cosy-corner.webp">
"""

HEAD = """<meta charset="utf-8">
{pixel}
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="https://peppin.ai{route}">
<meta name="robots" content="{robots}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Peppin">
<meta property="og:url" content="https://peppin.ai{route}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
{preload}<style>
  *{{box-sizing:border-box}}
  html{{-webkit-text-size-adjust:100%}}
  body{{margin:0;background:#F6F4F1;color:#2B2434;
    font-family:'Instrument Sans',system-ui,-apple-system,sans-serif;
    overflow-x:hidden}}
  img{{max-width:100%}}
  a:focus-visible,button:focus-visible{{outline:3px solid #5D4BC7;outline-offset:3px;border-radius:6px}}
  @media (prefers-reduced-motion:reduce){{
    *,*::before,*::after{{animation-duration:.001ms!important;animation-iteration-count:1!important;
      transition-duration:.001ms!important;scroll-behavior:auto!important}}
  }}
</style>
"""

SMS_WIRING = r"""
  // The CTAs. iOS wants sms:<number>&body=, Android wants ?body= — the iOS form on Android
  // silently drops the prefilled text, which is the entire point of the link.
  var NUMBER = "%s", MESSAGE = "%s";
  var SMS = "sms:" + NUMBER + (/Android/i.test(navigator.userAgent) ? "?" : "&") +
            "body=" + encodeURIComponent(MESSAGE);
  // Substituted into the template once, before any render. Wiring it onto live nodes instead
  // would be undone on the next render, because patch() syncs href back from the template.
  function withSms(tpl) { return tpl.split('href="#" data-sms="1"').join('href="' + SMS + '" data-sms="1"'); }
  function wireSms(root) {
    root.addEventListener("click", function (ev) {
      var a = ev.target.closest && ev.target.closest("[data-sms]");
      if (a) ping("cta_text_peppin_click");
    });
  }
  function ping(name) {
    try { if (window.fbq) window.fbq("trackCustom", name, { route: location.pathname }); } catch (e) {}
    try { if (window.peppinTrack) window.peppinTrack(name, { route: location.pathname }); } catch (e) {}
  }
""" % (SMS_NUMBER, SMS_BODY.replace('"', '\\"'))


def page(route, title, desc, body, robots="index, follow"):
    return (
        "<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n"
        + HEAD.format(pixel=PIXEL, title=title, desc=desc, route=route, robots=robots,
                      preload=(PRELOAD if route == "/" else ""))
        + "</head>\n<body>\n" + body + "\n</body>\n</html>\n"
    )


def js_string(s):
    """Embed markup as a JS template safely."""
    return ("`" + s.replace("\\", "\\\\").replace("`", "\\`").replace("${", "\\${") + "`")


def main():
    desk_m, desk_js = extract("peppin-desktop.dc.html")
    mob_m, mob_js = extract("peppin-mobile.dc.html")
    priv_m, priv_js = extract("peppin-privacy.dc.html")
    term_m, term_js = extract("peppin-terms.dc.html")
    supp_m, supp_js = extract("peppin-support.dc.html")

    desk_m, mob_m, priv_m, term_m, supp_m = map(rewrite, (desk_m, mob_m, priv_m, term_m, supp_m))
    desk_js, mob_js, priv_js, term_js, supp_js = map(fix_logic, (desk_js, mob_js, priv_js, term_js, supp_js))

    # ---- homepage: two deliberate compositions, one URL -------------------------------------
    # The handoff calls mobile "a deliberate recomposition, not a narrowed desktop", so this
    # mounts whichever matches and re-mounts when the breakpoint is crossed. Only one is ever
    # in the DOM, so there is no duplicate markup and no flash of the wrong layout.
    home_body = (
        '<div id="app"></div>\n<script>%s</script>\n<script>\n'
        '(function(){\n"use strict";\n%s\n'
        "var MOBILE_TPL = withSms(%s);\nvar DESKTOP_TPL = withSms(%s);\n\n"
        "var Mobile = (function(){\n%s\nreturn Component;\n})();\n\n"
        "var Desktop = (function(){\n%s\nreturn Component;\n})();\n\n"
        "var app = document.getElementById('app');\n"
        "var mq = window.matchMedia('(max-width: 760px)');\n"
        "var current = null, isMobile = null;\n"
        "function render(){\n"
        "  var m = mq.matches;\n"
        "  if (m === isMobile) return;\n"
        "  if (current && current.componentWillUnmount) current.componentWillUnmount();\n"
        "  isMobile = m;\n"
        "  current = window.dcMount(app, m ? MOBILE_TPL : DESKTOP_TPL, m ? Mobile : Desktop, { habit: 'gym' });\n"
        "  ping(m ? 'mobile_hero_view' : 'desktop_home_view');\n"
        "}\n"
        "wireSms(app);\nrender();\n"
        "if (mq.addEventListener) mq.addEventListener('change', render);\n"
        "else if (mq.addListener) mq.addListener(render);\n"
        ""
        "})();\n</script>"
    ) % (RUNTIME, SMS_WIRING, js_string(mob_m), js_string(desk_m), mob_js, desk_js)

    # ---- legal pages: standalone, full chrome ------------------------------------------------
    def legal(markup, logic):
        return (
            '<div id="app"></div>\n<script>%s</script>\n<script>\n(function(){\n"use strict";\n%s\n'
            "var TPL = withSms(%s);\n%s\n"
            "var app = document.getElementById('app');\n"
            "window.dcMount(app, TPL, Component, { embedded: false });\n"
            "wireSms(app);\n"
            "})();\n</script>"
        ) % (RUNTIME, SMS_WIRING, js_string(markup), logic)

    pages = [
        ("/", "index.html", "Peppin — One habit, one day at a time",
         "Peppin is a habit companion you use by text. Pick one habit, and Peppin checks in, "
         "keeps track, and grows as you keep showing up.", home_body, "index, follow"),
        ("/privacy", "privacy.html", "Privacy Policy | Peppin",
         "How Peppin collects, uses, protects and handles your information.",
         legal(priv_m, priv_js), "index, follow"),
        ("/support", "support.html", "Support | Peppin",
         "Answers to common Peppin questions about getting started, logging, reminders, billing and "
         "your data, plus how to reach the Peppin team at team@peppin.ai.",
         legal(supp_m, supp_js), "index, follow"),
        ("/terms", "terms.html", "Terms of Service | Peppin",
         "The terms governing your use of Peppin.",
         legal(term_m, term_js), "index, follow"),
    ]

    for route, fname, title, desc, body, robots in pages:
        html = page(route, title, desc, body, robots)
        io.open(os.path.join(OUT, fname), "w", encoding="utf-8").write(html)
        print("wrote public/%-13s %6.1f KB" % (fname, len(html.encode()) / 1024))


if __name__ == "__main__":
    main()
