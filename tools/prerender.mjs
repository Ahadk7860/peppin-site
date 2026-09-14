// Build-time prerender for the client-rendered pages.
//
// WHY: the pages built from design-src ship an empty <div id="app"> and render everything with
// JavaScript. A crawler that does not run JS received no text, no <h1> and no links at all.
// Google can render JS, but it recommends prerendering because content is then faster and more
// reliably available — and most other crawlers (link previews, AI crawlers, Bing's first pass)
// never run it.
//
// HOW: each page is loaded in jsdom and its OWN inline scripts run — the same runtime and the same
// logic class a browser runs — then #app is serialised back into the file. There is no second
// template path to drift out of sync with the real one. The runtime sees data-ssr on #app and
// patches the existing DOM on first load instead of replacing it.
//
//   node tools/prerender.mjs public/index.html public/support.html ...
import { readFileSync, writeFileSync } from "node:fs";
import { JSDOM, VirtualConsole } from "jsdom";

const files = process.argv.slice(2);
if (!files.length) {
  console.error("usage: prerender.mjs <file.html>...");
  process.exit(2);
}

let failed = false;

for (const file of files) {
  const source = readFileSync(file, "utf8");
  if (!source.includes('<div id="app"></div>')) {
    console.error(`prerender: ${file} has no empty #app mount (already prerendered?)`);
    failed = true;
    continue;
  }

  const errors = [];
  const vc = new VirtualConsole();
  vc.on("jsdomError", (e) => {
    // jsdom does not implement scrolling; that is not a page error.
    if (!/Not implemented: window\.scroll/.test(String(e && e.message))) errors.push(e);
  });

  const dom = new JSDOM(source, {
    url: "https://peppin.ai/",
    runScripts: "dangerously",
    pretendToBeVisual: true,
    virtualConsole: vc,
    beforeParse(window) {
      // Desktop is the canonical composition (the handoff calls it "canonical content and
      // copy"); on phones the runtime swaps in the mobile composition on first paint.
      window.matchMedia = (q) => ({
        matches: false, media: q,
        addEventListener() {}, removeEventListener() {}, addListener() {}, removeListener() {},
      });
      window.scrollTo = () => {};
      window.fbq = () => {};
    },
  });

  await new Promise((resolve) => {
    if (dom.window.document.readyState === "complete") resolve();
    else dom.window.addEventListener("load", resolve);
  });

  const app = dom.window.document.getElementById("app");
  const html = app ? app.innerHTML.trim() : "";
  const h1s = app ? app.querySelectorAll("h1").length : 0;
  dom.window.close(); // stops the hero interval and anything else the page scheduled

  if (errors.length) {
    console.error(`prerender: ${file} threw while rendering:\n  ${errors.map((e) => e.stack || e).join("\n  ")}`);
    failed = true;
    continue;
  }
  if (html.length < 200) {
    console.error(`prerender: ${file} rendered almost nothing (${html.length} chars)`);
    failed = true;
    continue;
  }

  const out = source.replace('<div id="app"></div>', `<div id="app" data-ssr>${html}</div>`);
  writeFileSync(file, out);
  console.log(`prerendered ${file.padEnd(22)} ${(html.length / 1024).toFixed(1).padStart(6)} KB of HTML, ${h1s} <h1>`);
}

process.exit(failed ? 1 : 0);
