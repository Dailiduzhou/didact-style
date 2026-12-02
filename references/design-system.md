# Didact Design System Reference

Exact visual tokens, layout equations, typography scale, and responsive behavior distilled from Rodrigo Pombo's [`pomb.us/build-your-own-react`](https://pomb.us/build-your-own-react/).

---

## 1. Color Palette (Restrained Duotone)

The signature visual calm of `build-your-own-react` comes from eliminating rainbow syntax highlighting and hard panel borders. Every surface uses one of two matte canvases and a single accent hue:

| Token | Value | Role |
|---|---|---|
| `--dark-bg` | `#202226` | Left 50% canvas & sticky code/diagram stage |
| `--light-text` | `#DFDDD9` | Base code identifiers, dark-side metadata, neutral SVG strokes |
| `--code-accent` | `#aaf6d9` | Duotone syntax highlight on dark canvas (keywords, strings, operators, punctuation, numbers, tags, builtins) & active diagram strokes |
| `--light-bg` | `#FAF9F5` | Right 50% warm editorial paper canvas |
| `--dark-text` | `rgb(51, 51, 51)` (`#333333`) | Body prose & headings on light canvas |
| `--inline-code` | `rgb(60, 120, 120)` | Inline `` `code` `` inside prose paragraphs |
| `--light-code-accent` | `#0f8f5e` | Syntax accent for standalone light-surface code blocks |
| `--muted` | `rgba(175, 173, 169, 0.5)` | Link underlines, horizontal rules, active step indicator bar |
| `--highlight` | `#ebfcf6` | Subtle optional callout / selection tint on light canvas |
| `--unfocused-opacity` | `0.28` (`0.3` original) | Dimmed opacity for out-of-focus code lines & inactive diagram nodes |

### Optional Calibrated Variants
When the user requests a different mood while preserving Didact's restrained duotone discipline, swap only the three accent tokens:

| Theme | `--code-accent` (Dark) | `--inline-code` (Light) | `--light-code-accent` (Light) |
|---|---|---|---|
| `classic` (Default) | `#aaf6d9` (Mint) | `rgb(60, 120, 120)` | `#0f8f5e` |
| `amber` | `#f6d59a` (Warm Gold) | `rgb(138, 92, 34)` | `#a86416` |
| `sky` | `#9fd8ff` (Blueprint Cyan) | `rgb(45, 102, 140)` | `#1668a8` |

### Why Duotone Syntax Highlighting Matters
On the dark `#202226` canvas, only two foreground tones exist:
- **Plain / identifiers / function calls**: `#DFDDD9`
- **Structural tokens** (`keyword`, `operator`, `punctuation`, `string`, `number`, `tag`, `attr-value`, `builtin`, `char`, `inserted`, `deleted`, `changed`): `#aaf6d9`
- **Comments** (`comment`, `cdata`, `doctype`): `#DFDDD9` in *italic* (`opacity: 0.72` optional)

Because the palette has low chromatic entropy, the eye immediately notices **opacity contrast** (`1.0` vs `0.28`) and **motion** (sliding lines), which carry the actual pedagogical signal.

---

## 2. Typography Scale

| Element | Font Family | Size | Weight | Line Height | Margin / Spacing |
|---|---|---|---|---|---|
| Body prose | `'Merriweather', 'Georgia', serif` | `16px` | `400` | `1.75` (`28px` vertical rhythm) | `p { margin-bottom: 28px; }` |
| Hero `<h1>` | `'Montserrat', sans-serif` | `40px` | `900` | `1.1` | `margin-bottom: 28px; padding-bottom: 80px;` |
| Section `<h2>` | `'Montserrat', sans-serif` | `28px` | `900` | `1.15` | `margin-top: 56px; margin-bottom: 28px;` |
| Step `<h3>` | `'Montserrat', sans-serif` | `23px` | `900` | `1.1` | `margin-top: 56px; margin-bottom: 28px;` |
| Code stage | `Consolas, Menlo, Monaco, 'JetBrains Mono', 'Courier New', monospace` | `15px` | `400` | `1.6` | `tab-size: 2; white-space: pre;` |
| Inline `<code>` | Monospace stack | `inherit` (`16px`) | `400` | `inherit` | `color: rgb(60, 120, 120);` (no noisy pill background) |
| Standalone `<pre>` | Monospace stack | `85%` | `400` | `1.6` | `padding-left: 14px; border-radius: 10px; background: #FAF9F5; white-space: pre-wrap;` |
| Hero Aside (author/date) | Body serif | `16px` / date `13.3px` | `400` | `1.75` | `padding-top: 7px;` |
| Blockquote | Body serif | `16px` | `400` | `1.75` | `margin: 0 28px 28px; opacity: 0.8;` |
| Links `<a>` | Inherit | `inherit` | `inherit` | `inherit` | `text-decoration: none; border-bottom: 1px solid var(--muted);` |

### Chinese / CJK Pairing (`lang="zh"` / `lang="zh-CN"`)
When authoring tutorials in Chinese (or mixed Chinese + English):
- **Headings**: `'Montserrat', 'Noto Sans SC', 'PingFang SC', 'Hiragino Sans GB', sans-serif` (`font-weight: 800–900`)
- **Prose**: `'Merriweather', 'Noto Serif SC', 'Songti SC', 'Source Han Serif SC', Georgia, serif` (`line-height: 1.85` for extra CJK inter-line airiness)
- Keep inline English identifiers in monospace teal (`rgb(60, 120, 120)`) for crisp contrast against Chinese serif prose.

---

## 3. Seam-Centered Split-Column Geometry

The most clever CSS trick in `pomb.us/build-your-own-react` is how both columns anchor symmetrically around the **exact 50% vertical seam** of the viewport:

```
┌────────────────── 50% (#202226) ──────────────────┃────────────────── 50% (#FAF9F5) ──────────────────┐
│                                                   ┃                                                   │
│        [ Author / Date ]  ←── 85px ──→            ┃            ←── 85px ──→  [ Hero Title (420px) ]   │
│         (right-aligned)                           ┃                                                   │
│                                                   ┃            ←── 85px ──→  [ Intro Prose (420px) ]  │
│                                                   ┃                                                   │
│   ┌─── Sticky Code Stage (420px) ───┐ ←─ 85px ─→  ┃  ←─ 85px ─→  │  [ Step 1 Prose (420px) ]          │
│   │  (position: sticky; top: 20vh;  │             ┃          bar │  (min-height: 400px;               │
│   │   height: 60vh;)                │             ┃      (left:-24px) flex align-items: center)       │
│   └─────────────────────────────────┘             ┃                                                   │
└───────────────────────────────────────────────────┃───────────────────────────────────────────────────┘
```

### Exact Desktop Equations (`min-width: 1000px`)
Let `C` = column width (default `420px`, customizable up to `500px` for verbose languages) and `G` = inner seam margin (`85px`):
- Page wrapper: `display: flex; min-width: calc(2 * C + 2 * G + 10px);` (original: `1020px`)
- Left backdrop `<aside class="dark-backdrop">`: `width: 50%; min-height: 100vh; background: #202226;`
- Right wrapper `<div class="light-canvas">`: `width: 50%; background: #FAF9F5;`
- `<main>` inside right wrapper: `width: C; padding-left: G; padding-top: 256px; padding-bottom: 256px;`
- **Hero Aside** (author/date positioned across the seam onto the dark canvas):
  - `position: absolute; right: calc(C + 2 * G);` (`590px` when `C=420, G=85`)
  - `text-align: right; color: #DFDDD9;`
- **Wave Container** (`.wave`):
  - Spans across the seam from inside `<main>` using negative left margin!
  - `width: calc(2 * C + 2 * G);` (`1010px` when `C=420, G=85`)
  - `margin-left: calc(-1 * (C + 2 * G));` (`-590px` when `C=420, G=85`)
  - `display: flex; position: relative; margin-bottom: 28px;`
- **Left Sticker Container** (`.sticker-container`):
  - `width: C; padding-right: G; box-sizing: content-box;` (or `width: calc(C + G); padding-right: G; box-sizing: border-box;`)
- **Sticky Stage** (`.sticker`):
  - `position: sticky; top: 20vh; height: 60vh; max-height: 60vh; width: 100%;`
- **Right Scroller Container** (`.scroller`):
  - `width: C; padding-left: G; box-sizing: content-box;`
- **Scroller Step** (`.scroller-step`):
  - `position: relative; min-height: 400px; display: flex; align-items: center;`
- **Step Progress Bar** (`.step-progress`):
  - `position: absolute; left: -24px; width: 3px; border-radius: 3px; background: var(--muted);`

---

## 4. Responsive Mobile Flip (`max-width: 999px`)

Below `1000px`, the horizontal split collapses seamlessly into a **vertical top-sticky scrollytelling layout**:

- Left dark backdrop collapses: `width: 0; display: none;`
- Right canvas fills viewport: `width: 100%;`
- `<main>`: `width: 420px; max-width: 84%; margin: 0 auto; padding: 112px 0;`
- Hero Aside: `position: static; text-align: left; color: var(--dark-text); margin-bottom: 24px;`
- Wave Container: `width: 100%; margin-left: 0; display: block;`
- **Sticker Container** flips to full-bleed top sticky viewport:
  ```css
  width: 100vw;
  margin-left: calc(50% - 50vw);
  position: sticky;
  top: 0;
  z-index: 10;
  height: 48vh; /* 50vh original */
  padding: 0 20px;
  box-sizing: border-box;
  background-color: var(--dark-bg);
  ```
- **Sticker**: `position: static; height: 100%; max-height: 100%; top: auto;`
- **Scroller**: `width: auto; padding-left: 0; padding-top: 64px;`
- **Focus Line Ratio**: shifts from `0.5` (middle of viewport) to **`0.72`** (near the vertical midpoint of the lower prose half beneath the `48vh` sticky code stage!).
- **CRITICAL CSS RULE**: Never put `overflow-x: hidden` on any ancestor of `position: sticky` (it silently breaks sticky positioning in Safari/Chrome!). Use `overflow-x: clip` on `body` / root wrapper instead.

---

## 5. Footer & Article Closing Rhythm

`build-your-own-react` closes quietly inside the right prose column:
- Centered ornamental divider (`***`, `font-size: 2rem; letter-spacing: 0.3em; opacity: 0.6;`)
- Short author bio or final summary links (`padding-top: 28px`)
- Clean generous bottom margin (`256px` desktop / `112px` mobile) so the final wave's last step can comfortably scroll all the way through the viewport center!
