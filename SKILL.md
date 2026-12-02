---
name: didact-style
description: Create interactive, scroll-driven technical tutorials and code walkthroughs in the iconic "Didact" / Rodrigo Pombo (pomb.us/build-your-own-react) visual style — a 50/50 split-column layout with dark matte code on the left and warm editorial prose on the right, where code dynamically diffs, morphs, focuses, and pans as the reader scrolls through explanations. Make sure to use this skill whenever the user asks for a "build your own X" tutorial, a pomb.us / Didact / Code Hike / Code Surfer style webpage, a left-code right-text split-column learning page, a scrollycoding / scrollytelling code walkthrough, or wants to turn code or a technical concept into an interactive scroll-synced visual explanation, even if they don't explicitly say "didact".
---

# Didact Style — Scrollycoding Tutorial Skill

Create deeply readable, scroll-driven interactive technical tutorials modeled directly on Rodrigo Pombo's [`pomb.us/build-your-own-react`](https://pomb.us/build-your-own-react/) ("Didact").

## Why This Style Works for Learning

Traditional technical posts force the reader's eyes to bounce between scattered static code blocks and distant paragraphs, losing mental context every time the code evolves. The Didact style solves this through four tightly coupled choices:

1. **Dual-Canvas Split Geometry**: The viewport is split cleanly down the vertical centerline (`50% / 50%`). The left half is a calm dark charcoal stage (`#202226`) where code and diagrams float directly on the canvas without heavy window chrome or card boxes; the right half is warm editorial paper (`#FAF9F5`) with narrow, book-like typography (`420px` measure).
2. **Restrained Duotone Code Palette**: Rather than rainbow syntax highlighting that competes with the explanation, code uses only warm stone text (`#DFDDD9`) and a single luminous mint accent (`#aaf6d9`) plus italic comments. Because color noise is gone, **opacity** (`1.0` focused vs `0.28` dimmed context) becomes an unmistakable spotlight.
3. **Continuous Diff-Morphing Choreography**: As the reader scrolls from step to step, unchanged lines stay anchored in place, deleted lines slide left and collapse, inserted lines expand and slide in from the right, and the viewport smoothly pans to center the focused lines. The learner watches a living codebase evolve instead of playing spot-the-difference.
4. **Paced Narrative Rhythm**: Each prose beat gets generous vertical breathing room (`min-height: 400px`) and a slim left-margin progress bar, encouraging one clear idea per scroll stop.

---

## Choose a Delivery Mode

### Mode A: Standalone Interactive HTML (Default — Recommended)
Best when the user wants a ready-to-open learning page, interactive blog post, shareable tutorial, or demo without build-tool overhead.

1. Write the tutorial in the clean **`.didact.md`** format (or structured `.json`) described below.
2. Compile it with the bundled zero-dependency generator script:
   ```bash
   python3 <skill-dir>/scripts/build_didact.py tutorial.didact.md -o index.html
   ```
   This embeds the exact Didact CSS, duotone pre-tokenized syntax highlighting, LCS diff-morphing runtime, `DiagramWave` crossfading, and responsive mobile flip (`< 1000px`) into a single self-contained, offline-capable HTML file.

### Mode B: Native Framework Integration (React / Next.js / Vite / Astro)
Best when the user already has a web app or docs site and wants Didact components built natively into their codebase.

- Read [`references/design-system.md`](references/design-system.md) for the exact CSS variables, seam-centered layout equations, typography scale, and responsive rules.
- Read [`references/animation-architecture.md`](references/animation-architecture.md) for the scroll-progress mapping, spring smoothing, LCS 3-phase line morphing, auto-panning, and auto-scaling formulas.
- Inspect [`assets/didact-template.html`](assets/didact-template.html) as the working reference implementation.

---

## Pedagogical Choreography Rules

Visual polish alone is only half of Didact; how you structure the lesson determines whether the reader actually learns.

1. **Start with a Tiny Familiar Anchor ("Step Zero")**: Open the first `code-wave` with 3–8 lines the reader already recognizes (e.g., usage code, a naive baseline, or a minimal skeleton), then evolve it incrementally.
2. **One Micro-Change per Step**: Aim for 1–6 added, modified, or focused lines per scroll step, paired with 1–3 crisp paragraphs (roughly 40–110 words) on the right. If an explanation grows longer than ~3 paragraphs, split it into two steps that spotlight different lines of the same code snapshot!
3. **Keep Context Visible, Dim the Rest**: Avoid replacing the entire code snippet with an isolated fragment whenever possible. Keep the surrounding function/file in place and use `focus=` to spotlight only the lines currently being explained. Unfocused lines dim to `0.28` opacity, preserving the learner's spatial map.
4. **Alternate Waves with Breathing Room**: Use normal right-column prose (leaving the dark left half calm) for introductions, step outlines, transitions between major chapters, and wrap-up notes. Pull the reader into a `:::code-wave` for code evolution and `:::diagram-wave` for conceptual models (trees, pipelines, memory layouts, state machines).
5. **Keep Lines Concise**: Aim for ≤ 48–56 characters per line of code when practical (matching Didact's tight `420px–480px` code column). The runtime auto-scales wider lines cleanly, so long lines will never clip, but concise lines stay crisp and readable at 1:1 scale.
6. **Close with the Complete Picture**: End major sections or the article with a full-code step (`focus=all`) or a concise recap so the reader leaves with a unified mental model.

---

## Authoring Format (`.didact.md`)

The bundled compiler accepts a lightweight Markdown superset with YAML-style frontmatter and two wave directives: `:::code-wave` and `:::diagram-wave`.

### Frontmatter
```markdown
---
title: Build your own Mini State Manager
author: Your Name
date: December 2, 2026
lang: en
theme: classic
---
```
- `lang`: HTML language attribute (`en`, `zh-CN`, etc.). Setting `zh-CN` / `zh` automatically enables the refined CJK typography pairing (`Noto Sans SC` + `Noto Serif SC` + system fallbacks) alongside `Montserrat` and `Merriweather`.
- `theme`: `classic` (default — authentic `#aaf6d9` Didact mint), `amber` (`#f6d59a` warm editorial gold), or `sky` (`#9fd8ff` crisp blueprint cyan).

### Regular Prose (Right Column)
Standard Markdown outside any wave renders in the warm light right column (`#FAF9F5`):
- `##` / `###` headings (`Montserrat 900`), paragraphs (`Merriweather`), bullet/numbered lists, `**bold**`, `*italic*`, `` `inline code` `` (rendered in muted teal `rgb(60, 120, 120)`), `[links](url)` (muted bottom hairline), `> blockquotes`, `---` dividers, and standalone fenced code blocks (rendered on light paper with `#0f8f5e` emerald accents).

### `:::code-wave` (Scroll-Driven Dynamic Code)
Inside `:::code-wave ... :::`, **each fenced code block starts a new scroll step**, and all Markdown immediately following that code block (until the next code block or closing `:::`) becomes the explanatory prose on the right for that step.

````markdown
:::code-wave

```js focus=1:3
const element = <h1 title="foo">Hello</h1>
const container = document.getElementById("root")
ReactDOM.render(element, container)
```

### Step Zero: Review

We start with a tiny three-line app. The first line defines an element,
the second grabs a DOM node, and the third mounts it.

```js focus=1
const element = <h1 title="foo">Hello</h1>
const container = document.getElementById("root")
ReactDOM.render(element, container)
```

Focus on line 1. JSX is just syntax sugar that a compiler transforms
into a plain function call to `createElement`.

```js focus=1:5
const element = {
  type: "h1",
  props: { title: "foo", children: "Hello" },
}
const container = document.getElementById("root")
ReactDOM.render(element, container)
```

Replacing the JSX gives us a plain JavaScript object with `type` and `props`.

:::
````

#### Focus Metastring Syntax
Attach `focus=...` on the opening fence line (after the language identifier):
- `focus=all` (or omitted): every line at full opacity (`1.0`).
- `focus=1,4,7:10`: highlights line 1, line 4, and lines 7–10 (1-indexed); all other lines dim to `0.28`.
- `focus=2[7:18]`: highlights characters 7 through 18 (1-indexed, inclusive) on line 2 while dimming the rest of line 2 and other lines!
- `focus=diff`: automatically computes the diff against the previous step and focuses only newly added/changed lines!
- Optional `title="createElement.js"` on the fence line displays a minimal subtle filename label above the code stage when switching across files.

Supported built-in offline syntax highlighting languages: `js`, `jsx`, `ts`, `tsx`, `python`/`py`, `rust`/`rs`, `go`, `c`, `cpp`, `java`, `html`, `css`, `sql`, `bash`/`sh`, `json` (other languages render cleanly in stone monochrome).

### `:::diagram-wave` (Scroll-Driven Sticky SVG / Visuals)
Just like `ImageWave` in `build-your-own-react` (used for the Fiber tree diagrams), `:::diagram-wave` pairs sticky dark-canvas visuals on the left with scrolling prose steps on the right. Each `:::frame` block begins a new visual step:

````markdown
:::diagram-wave

:::frame
<svg viewBox="0 0 360 240" width="360" height="240">
  <!-- Use #DFDDD9 for structure lines/text and #aaf6d9 for active highlights -->
  <circle cx="180" cy="50" r="24" fill="none" stroke="#aaf6d9" stroke-width="2"/>
  <text x="180" y="55" text-anchor="middle" fill="#DFDDD9" font-size="13">root</text>
</svg>
:::

Each node in our tree links directly to its first child, its next sibling,
and its parent—making traversal interruptible at any node.

:::frame
<svg viewBox="0 0 360 240" width="360" height="240">
  <circle cx="180" cy="50" r="24" fill="none" stroke="#DFDDD9" stroke-width="1.5" opacity="0.45"/>
  <circle cx="110" cy="150" r="24" fill="none" stroke="#aaf6d9" stroke-width="2"/>
  <line x1="166" y1="70" x2="124" y2="130" stroke="#aaf6d9" stroke-width="2"/>
  <text x="180" y="55" text-anchor="middle" fill="#DFDDD9" opacity="0.45" font-size="13">root</text>
  <text x="110" y="155" text-anchor="middle" fill="#DFDDD9" font-size="13">div</text>
</svg>
:::

When we finish work on `root`, we descend to its `child` pointer first.

:::
````

Keep SVGs transparent (no white background rectangles) and use the dark-stage palette (`#DFDDD9` muted structure, `#aaf6d9` active highlight, `rgba(223,221,217,0.35)` inactive nodes) so diagrams feel native to the dark left half.

### JSON Input Alternative
`scripts/build_didact.py` also accepts `.json` input (auto-detected by extension) with schema:
```json
{
  "title": "Build your own ...",
  "author": "Author Name",
  "date": "2026-12-02",
  "lang": "en",
  "theme": "classic",
  "footer": "Optional markdown footer",
  "blocks": [
    { "type": "prose", "markdown": "Intro paragraphs..." },
    {
      "type": "code-wave",
      "steps": [
        { "lang": "js", "code": "...", "focus": "1:3", "title": "", "prose": "Markdown..." }
      ]
    },
    {
      "type": "diagram-wave",
      "steps": [
        { "html": "<svg>...</svg>", "prose": "Markdown..." }
      ]
    }
  ]
}
```

---

## Build & Verification Workflow

1. Save your authored source (e.g. `tutorial.didact.md`).
2. Run the compiler:
   ```bash
   python3 <skill-dir>/scripts/build_didact.py tutorial.didact.md -o index.html
   ```
   Optional flags:
   - `--theme classic|amber|sky` — override frontmatter theme.
   - `--code-width 460` — widen the symmetric code/prose columns if the tutorial's language is inherently verbose (default `420` px, authentic Didact; `460`–`500` px works nicely for Rust/Java/TypeScript).
   - `--strict` — fail on any focus line-range warning.
3. Verify the build output:
   - Confirm the compiler prints zero warnings (every `focus=` range falls within actual line counts, every wave has ≥ 1 step).
   - Open `index.html` in a browser (or inspect generated output) and check:
     - Desktop (`≥ 1000px`): 50/50 split seam, hero author/date aligned right on the dark half, smooth line slide/collapse/expand morphing while scrolling, active left-edge step progress bar moving cleanly.
     - Narrow/mobile (`< 1000px`): dark code stage flips smoothly to `50vh` top sticky header while prose scrolls underneath without horizontal scrollbar overflow.

---

## Bundled Resources

- **`references/design-system.md`** — Exact design tokens, color values, seam geometry math, typography scale (including CJK pairings), and responsive breakpoints extracted from `pomb.us/build-your-own-react`. Read when customizing styles or porting to another framework.
- **`references/animation-architecture.md`** — Mathematical specification of scroll-progress mapping, spring physics, LCS 3-phase diff choreography, auto-panning, auto-scaling, and sticky CSS gotchas. Read when modifying animations or building a custom React/Vue/Svelte engine.
- **`assets/didact-template.html`** — The self-contained HTML/CSS/JS engine template compiled by `scripts/build_didact.py`.
- **`scripts/build_didact.py`** — Deterministic `.didact.md` / `.json` → standalone HTML compiler with built-in offline duotone syntax highlighter and validation.
