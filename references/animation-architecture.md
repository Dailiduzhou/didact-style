# Didact Animation & Scroll Choreography Architecture

Technical specification of the scroll-driven code morphing, focus dimming, auto-framing, and spring progress mechanics extracted from `pomb.us/build-your-own-react` (Code Surfer + `gatsby-theme-waves`).

---

## 1. Continuous Scroll-to-Progress Mapping

Each `CodeWave` or `DiagramWave` contains $N$ prose steps indexed $i \in \{0, 1, \dots, N-1\}$. Rather than snapping abruptly on `IntersectionObserver` thresholds, Didact computes a **continuous floating-point progress** $p \in [0, N-1]$:

1. Determine the **viewport focus line** $Y_{\text{focus}}$:
   - Desktop (`window.innerWidth >= 1000`): $Y_{\text{focus}} = 0.5 \times H_{\text{viewport}}$
   - Mobile (`window.innerWidth < 1000`): $Y_{\text{focus}} = 0.72 \times H_{\text{viewport}}$ (vertically centered inside the prose half below the sticky code header)
2. For each step element $i$, measure its bounding rectangle $(top_i, bottom_i)$ and center $c_i = (top_i + bottom_i)/2$.
3. Map $Y_{\text{focus}}$ smoothly across step centers:
   - If $Y_{\text{focus}} \le c_0$: $p_{\text{target}} = 0$
   - If $Y_{\text{focus}} \ge c_{N-1}$: $p_{\text{target}} = N - 1$
   - If $c_i \le Y_{\text{focus}} \le c_{i+1}$:
     $$p_{\text{target}} = i + \frac{Y_{\text{focus}} - c_i}{c_{i+1} - c_i}$$
   - Optional slight plateau easing (e.g., hold step $i$ cleanly while $Y_{\text{focus}}$ passes through the core paragraph, then transition smoothly across the gap between steps) makes reading feel even calmer while preserving continuous scrubbability!

---

## 2. Spring Smoothing (Zero Idle CPU)

Raw scroll events jump in discrete wheel notches. Didact passes $p_{\text{target}}$ through a damped harmonic spring (original parameters: `damping: 14, mass: 0.1`):

```js
// Critically damped / snappy spring step (dt clamped to <= 32ms)
const stiffness = 180;
const damping = 24;
const accel = (target - current) * stiffness - velocity * damping;
velocity += accel * dt;
current += velocity * dt;
```

- When `|target - current| < 0.0005 && |velocity| < 0.0005`, snap `current = target`, set `velocity = 0`, and **stop the `requestAnimationFrame` loop** until the next scroll or resize event.
- If `window.matchMedia('(prefers-reduced-motion: reduce)').matches`, bypass spring physics and jump directly (`current = Math.round(target)`).

---

## 3. Left-Margin Step Indicator Bar

Every `.scroller-step` has a slim left indicator (`left: -24px; border-radius: 3px; background: var(--muted)`).
Given `raw = Math.floor(target)` (or continuous `target`) and smoothed `p`:

```js
const u = Math.min(p, target);
const c = Math.max(p, target);
// For step index i:
const start = Math.max(u - i, 0);
const end = Math.min(c + 1 - i, 1);
if (end <= start) {
  bar.style.top = "0%";
  bar.style.bottom = "100%";
  bar.style.opacity = "0";
} else {
  bar.style.top = (start * 100) + "%";
  bar.style.bottom = (100 - end * 100) + "%";
  bar.style.width = (3 / (1 + c - u)) + "px";
  bar.style.opacity = "1";
}
```
Notice how the bar subtly thins and stretches across step boundaries while you scroll fast, then settles into a crisp `3px` vertical bar alongside the active step—giving tactile physical feedback without distracting color.

---

## 4. Three-Phase LCS Code Diff-Morphing

Between step $k = \lfloor p \rfloor$ and step $k + 1$, let $t = p - k \in [0, 1]$.

### Step A: Line Alignment via LCS
Run Longest Common Subsequence (LCS) on the raw trimmed/exact lines of `step[k]` and `step[k+1]`. This produces a unified ordered list of rendered lines for the transition $(k \to k+1)$, where every line has one of three roles:
- **`stay`**: present in both `step[k]` and `step[k+1]`
- **`exit`** (deleted): present only in `step[k]`
- **`enter`** (inserted): present only in `step[k+1]`

### Step B: Three-Phase Choreography over $t \in [0, 1]$
Matches the exact timeline discovered in `pomb.us/build-your-own-react`:

| Phase | $t$ Range | `exit` (Deleted) Lines | `stay` (Unchanged) Lines | `enter` (Inserted) Lines |
|---|---|---|---|---|
| **1. Exit Slide** | `[0.00, 0.25]` | `opacity: oldOp → 0`, `translateX: 0 → -220px`, `height: lineH` | `height: lineH`, focus opacity begins smooth lerp | `height: 0`, `opacity: 0`, `translateX: 220px` |
| **2. Reflow** | `[0.25, 0.75]` | `height: lineH → 0`, `opacity: 0` | Smoothly glide vertically as surrounding lines collapse/expand; opacity lerps `oldOp → newOp` | `height: 0 → lineH`, `opacity: 0`, `translateX: 220px` |
| **3. Enter Slide** | `[0.75, 1.00]` | `height: 0`, `opacity: 0` | `height: lineH`, `opacity: newOp` | `height: lineH`, `opacity: 0 → newOp`, `translateX: 220px → 0` |

Apply smoothstep or ease-out-cubic to each local sub-progress $u \in [0, 1]$:
```js
const ease = (u) => {
  const c = Math.max(0, Math.min(1, u));
  return c * c * (3 - 2 * c);
};
```
And for multi-line insertions/deletions, a tiny stagger across lines within the `0.25` slide window makes blocks cascade gracefully rather than moving like a rigid brick.

### Step C: Line & Character-Range Focusing
- Each step stores a focus map:
  - `lineFocus[lineIdx] === true`: whole line at `opacity: 1.0`
  - `lineFocus[lineIdx] === false`: whole line at `opacity: 0.28`
  - `lineFocus[lineIdx] === [[startCol, endCol], ...]`: line wrapper at `1.0`, while characters outside the column ranges render at `0.28` and characters inside render at `1.0`.
- When transitioning `oldOp → newOp` on a `stay` line, interpolate linearly/smoothstepped over $t \in [0.15, 0.85]$.

---

## 5. Auto-Focus Vertical Panning & Horizontal Auto-Scaling

A large code file (e.g., 60+ lines in Step VIII of `build-your-own-react`) must still fit comfortably inside the `60vh` sticky stage without manual inner scrollbars:

### Vertical Auto-Centering
For step $k$:
1. Find the first and last focused line indices $(f_{\min}, f_{\max})$ in step $k$ (defaulting to all lines if `focus=all`).
2. Compute the vertical midpoint of the focused band in unscaled code coordinates:
   $$y_{\text{mid}}(k) = \left(\frac{f_{\min} + f_{\max} + 1}{2}\right) \times \text{lineHeight}$$
3. Interpolate between step $k$ and $k+1$ using the unified transition layout coordinates:
   $$y_{\text{focus}}(t) = \text{lerp}(y_{\text{mid}}(k), y_{\text{mid}}(k+1), \text{ease}(t))$$
4. Translate the code block inside the stage of height $H_{\text{stage}}$:
   $$\text{offsetY} = \frac{H_{\text{stage}}}{2} - y_{\text{focus}}(t) \times \text{scale}(t)$$
   Clamp gently if the entire code block is shorter than $H_{\text{stage}}$ so short 3–10 line snippets sit centered calmly without drifting off-screen.

### Horizontal Auto-Scaling
Measure the natural pixel width $W_{\text{code}}(k)$ of the longest line in step $k$ (e.g., via an off-screen monospace measurement or `scrollWidth` of the rendered lines). Compare to the stage's inner width $W_{\text{stage}}$:
$$\text{scale}(k) = \min\left(1,\; \frac{W_{\text{stage}}}{W_{\text{code}}(k) + 8}\right)$$
Interpolate $\text{scale}(t) = \text{lerp}(\text{scale}(k), \text{scale}(k+1), \text{ease}(t))$ and apply `transform: translateY(offsetY) scale(scale)` with `transform-origin: 0 0`.
- Result: Short lines render at crisp 1:1 scale; occasional long lines smoothly zoom down just enough to remain 100% legible with zero horizontal scrollbars or clipping.

---

## 6. DiagramWave Transitions

For `DiagramWave` (sticky SVG/HTML visuals):
- Stack frames absolutely inside the centered `60vh` (desktop) / `48vh` (mobile) sticky dark container (`display: flex; align-items: center; justify-content: center;`).
- At progress $p \in [0, N-1]$ with $k = \lfloor p \rfloor, t = p - k$:
  - Frame $k$: `opacity = 1 - ease(t)`, `transform = translateY(${-12 * ease(t)}px) scale(${1 - 0.02 * ease(t)})`
  - Frame $k+1$: `opacity = ease(t)`, `transform = translateY(${12 * (1 - ease(t))}px) scale(${0.98 + 0.02 * ease(t)})`
  - All other frames: `opacity = 0`, `pointer-events: none`.
- This creates a whisper-quiet editorial crossfade matching `build-your-own-react`'s Fiber tree progression.
