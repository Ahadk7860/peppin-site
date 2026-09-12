# Peppin.ai — build handoff for Claude Code

Four designed pages, the assets they use, and the rules that keep them correct.

## What's in here

| File | What it is |
| --- | --- |
| `peppin-desktop.dc.html` | The desktop homepage. Canonical content and copy. |
| `peppin-mobile.dc.html` | The mobile homepage — a deliberate recomposition, not a narrowed desktop. |
| `peppin-terms.dc.html` | Terms of Service. |
| `peppin-privacy.dc.html` | Privacy Policy. |
| `assets/peppin/**` | Normalised penguin art, 42 stage × outfit renders + `hero/` + `logo.png`. |
| `assets/bg/**` | Three room scenes: cosy corner, sunny window, snow day (aurora). |
| `support.js` | Runtime for the design files only. Not part of production. |

## Read this before you start

These are **design deliverables, not production source.** Each `.dc.html` is a design-tool
document: markup plus a small logic class, rendered by `support.js`. Open them in a browser to
see the intended result, and lift the markup, inline styles, copy and behaviour into your own
stack. Do not ship `support.js`.

Translating them:

- Markup between `<x-dc>` tags is ordinary HTML with inline styles. Copy it directly.
- `{{ name }}` holes read from the `renderVals()` return in the `<script data-dc-script>` block.
- `<sc-for list="{{ items }}" as="item">` is a loop over an array from `renderVals()`.
- `<sc-if value="{{ flag }}">` is a conditional.
- `ref="{{ xRef }}"` callbacks set image `src` imperatively. In your stack these are just `src`
  attributes bound to state.

Everything else — colours, spacing, typography, the animations — is plain CSS.

## Design tokens

Type: **Instrument Sans** (Google Fonts, weights 400/500/600/700). Nothing else, anywhere.
Weight never exceeds 700.

| Token | Value | Use |
| --- | --- | --- |
| ink | `#2B2434` | headings, numbers, primary text |
| ink muted | `#5F5770` | body copy, captions, meta — the minimum for text on cream |
| violet | `#5D4BC7` | CTAs, progress, accents, active states |
| violet dark | `#4E3EB0` | hover, badge ink |
| violet tint | `#F1EEFB` | shell/reward rows, chips |
| violet tint 2 | `#F7F5FC` | selected rows, soft panels |
| canvas | `#F6F4F1` | page background |
| canvas alt | `#EDEBE6` | alternate section ground |
| lavender | `#EDE9FC` | scene backdrop |
| dark | `#2B2434` | the one dark section |
| surface | `#FFFFFF` | cards |
| bubble grey | `#EFEDF3` | Peppin's chat bubbles |
| hairline | `rgba(43,36,52,0.06–0.12)` | borders |

**Do not use `#8A8395` for text.** It measures ~3.3:1 on cream and fails contrast. It was
replaced with `#5F5770` everywhere; keep it that way.

## Mobile spacing scale

Sections use three values only. Neighbouring sections share the gap — never stack two large
paddings, which is what caused the original dead zones.

```
tight     clamp(16px, 3vw,   28px)   related sections
standard  clamp(20px, 4vw,   30px)   default
large     clamp(30px, 6.5vw, 48px)   chapter change (into/out of the dark section)
```

No boundary between major sections should exceed ~88px on mobile. Horizontal padding is 20px.

## The hero is the strictest part of the build

The mobile hero must fit one viewport with nothing clipped, at 375×667 through 430×932.

- `min-height: calc(100svh - 60px)` with `100dvh` after it and a `100vh` fallback in
  `@supports not (height: 100svh)`. Never plain `100vh` alone — mobile browser chrome clips it.
- `<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">`
  plus `env(safe-area-inset-*)` on the nav, sticky CTA and footer.
- Priority when space runs short: never hide the headline, never hide the CTA, never crop
  Peppin. Shrink the illustration, then the spacing. The scene box is capped with
  `max-height: min(40svh, 330px)`.
- The scene box uses `flex: 1; align-self: stretch` with a `min-height` floor. It must **not**
  use `height: 100%` — inside a flex item whose height comes from `flex: 1` that percentage has
  nothing to resolve against and the box collapses to zero. This bug shipped once already.

## Penguin art rules

The art in `assets/peppin/` has been normalised: every file is 512×512 with the artwork
alpha-trimmed and placed in a fixed safe area — **12% top, 8% sides, 6% bottom, feet on a 94%
baseline, horizontally centred.** That geometry is why no per-image nudges are needed.

Rendering rules:

- Always `object-fit: contain`, `object-position: center bottom`. Never `cover` on a character.
- No transforms, no negative margins, no per-image offsets. If it doesn't fit, make it smaller.
- Headwear needs the 12% headroom — beanie and earmuffs are the tall cases.

Three source files in the original art drop were exported with the head touching row 0 of the
canvas, so pixels are genuinely missing: `stage-1/backpack` (179px cut), `stage-5/backpack`
(27px) and `stage-6/backpack` (68px). The normalised copies are usable at small sizes but the
crown is flat. **Re-export those three with transparent space above the head.** Do not use them
at hero scale.

`hero/stage-6-sweater.png` is a 2× upscale with a light unsharp mask, for the one place a large
clothed penguin is needed. Every clothed render in the drop is a 512px cell from a six-up sheet,
so that is the resolution ceiling until you export larger art.

## Behaviour to implement

**Mobile**

- Hero cycles three growth states every 3800ms with a 0.9s crossfade (two stacked `<img>`
  layers, opacity swapped): day 12 beanie / cosy corner, day 34 scarf / sunny window, day 91
  sweater / snow day. The "days together" counter and the progress dots follow the state.
- Sticky bottom CTA appears once `scrollY > innerHeight * 0.85` and hides within 640px of the
  document end so it never covers the final CTA. Respects the bottom safe area.
- Hamburger opens a top sheet: The science, How it works, Peppin, Privacy, Terms.
- "Read the research →" opens a bottom sheet holding the three studies. Citations live there,
  not inline between sections.
- Habit picker: six options, two columns, 56px tap targets. Selecting one rewrites the
  conversation card below it (badge, Peppin's question, the reply, Peppin's close).
- No scroll-snap on the page. Free scrolling was an explicit requirement.
- `@media (prefers-reduced-motion: reduce)` disables all animation and transitions.

**Desktop**

- Same hero cycle and habit picker.
- "Read the science" toggles a disclosure holding the evidence paragraphs.
- Footer Privacy/Terms swap the page body in place; the legal documents accept an `embedded`
  flag that hides their own nav and footer when mounted inside the site. Standalone they render
  full chrome.
- Nav section links hide below 760px, leaving only the CTA — without this the nav forced 85px of
  horizontal overflow on phones.

## Claims that are not yet substantiated

Treat these as blockers for launch, not copy decisions:

- **"72% still completing their habit after 14 days" and the "26%" comparison, plus the whole
  retention chart,** originated as illustrative placeholder data. The caption marking them as
  such was removed at the client's request. They must be replaced with real study results or
  removed before publishing.
- **"Loved by 1,000+ habit-builders"** and the five stars need real numbers and real users.
- The avatars in that badge are penguin renders standing in for user photos. Real photos need
  permission.
- Legal pages assert that Peppin does not use private conversation content to train
  general-purpose models, and does not sell conversation content. Both must match your actual
  AI vendor terms and analytics setup.
- `[GOVERNING LAW STATE]` in Terms §22 and §23 is the only unfilled placeholder left.

## Performance targets

LCP < 2.5s, CLS < 0.1.

- Hero art is preloaded; everything below the fold is `loading="lazy"` with explicit
  `width`/`height` to prevent shift.
- Convert the PNGs to WebP/AVIF with srcsets. They are currently unoptimised PNGs.
- The pages ship no framework and no third-party script. Keep it that way if you can.

## QA

Widths: 375, 390, 393, 412, 430, 768, 1024, 1280, 1440.
Check `document.documentElement.scrollWidth === clientWidth` at every one — zero horizontal
overflow is a hard requirement, and two separate overflow bugs have already been fixed here.

Also verify: hero fits one viewport with browser bars both expanded and collapsed; the full
penguin silhouette including headwear is visible in every frame; 44px minimum tap targets; text
contrast at 4.5:1; heading hierarchy is semantic; reduced-motion honoured.

## Suggested analytics events

`mobile_hero_view`, `mobile_hero_cta_click`, `science_section_view`, `accountability_demo_view`,
`progression_section_view`, `habit_selected`, `sticky_cta_click`, `final_cta_click`, plus scroll
depth at 25/50/75/90%. Track mobile separately from desktop.

Contact for anything ambiguous: team@peppin.ai
