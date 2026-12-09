# Motion tokens

Provenance:
- **Apple** = documented by Apple (APIs, WWDC sessions).
- **Observed** = matches the behavior of Apple's own controls, reverse-engineered by others; not documented by Apple.
- **Heuristic** = common practice tuned to feel Apple-like; not published by Apple. Treat as defaults, tune by eye.

All springs are expressed as Apple's `duration` (perceptual duration, s) and `bounce` (−1 < bounce < 1). Convert with `python3 ${CLAUDE_PLUGIN_ROOT}/skills/apple-motion/scripts/motion.py spring <duration> <bounce>`.

## Button presses (Heuristic)

| Token | Use for | Typical scale | Press-in | Release (default · range) |
|---|---|---|---|---|
| `press.utility` | nav bar, list row, form action | 0.97 | 0.15 · 0 | 0.25 · 0  (0.20–0.25 · 0) |
| `press.primary` | Confirm, Buy, pill CTA | 0.96 | 0.15 · 0 | 0.30 · 0.10  (0.25–0.30 · 0.10–0.15) |
| `press.expressive` | like, play/pause, game UI | 0.92 | 0.15 · 0 | 0.35 · 0.25  (0.30–0.35 · 0.25–0.30) |
| `press.card` | large card, tile, widget | 0.98 | 0.15 · 0 | 0.35 · 0  (0.30–0.40 · 0–0.05) |
| `press.morph` | FAB → sheet, button → menu | 0.96 then expand | 0.15 · 0 | 0.40 · 0.10  (0.35–0.45 · 0.10–0.15) |

Highlight on press (Heuristic): opacity 0.75–0.85, or a 10–15% black/white overlay. Default: 0.8 opacity.

### Press scale from size (Heuristic)
Fixed scales look wrong across sizes: 0.95 moves a 44pt icon ~1pt per edge but a 350pt card ~9pt. When the width is known, target a constant edge inset Δp instead:

```
scale = (W − 2·Δp) / W        Δp = 2–4pt   clamp to [0.90, 0.98]
```

Default Δp by token: utility 2, primary 3, expressive 4, card 3.5.
Examples: 44pt @2 → 0.91 · 160pt @3 → 0.96 · 360pt @3.5 → 0.98.

Note: the formula gives 0.91 for a 44pt icon while the table says 0.97 for utility buttons. When the size is known, the formula wins; if a small nav button feels too punchy, drop Δp to 1–1.5.

## Release timing by travel distance (Heuristic)

For elements that move or morph (translation, a menu opening, a sheet), not for the press tokens above. Those keep their own release springs: `press.primary`, `press.expressive` and `press.card` are deliberately slower than a 20pt move would suggest, so the rebound reads as weight and, for expressive, as bounce.

| Visual travel | Duration |
|---|---|
| < 20pt | 0.20–0.25s |
| 20–150pt (pills, menus) | 0.30–0.35s |
| > 150pt (to full screen / modal) | 0.40–0.50s |

## Boundaries

| Token | Value | Provenance |
|---|---|---|
| `rubber.c` | 0.55 | Observed (UIScrollView) |
| `rubber.formula` | `offset = (1 − 1/(x·c/d + 1)) · d` | Observed (UIScrollView) |
| `rubber.simple` | `offset = x^0.7` (exponent 0–1) | Heuristic, for sheets/cards |
| `snapback` | 0.40 · 0  (0.30–0.45; bounce 0, up to 0.15 only after a flick) | Heuristic |

`x` = raw drag distance past the limit, `d` = container dimension along the drag axis.

## SwiftUI presets (Apple)

| Preset | Bounce | Notes |
|---|---|---|
| `.smooth` | 0 | Use for zero-bounce springs |
| `.snappy` | small built-in bounce (~0.15) | `.snappy(extraBounce: 0)` is **not** bounce 0 |
| `.bouncy` | higher (~0.3) | Expressive moments only |

All presets default to duration 0.5; pass `duration:` to override. For exact control use `.spring(duration:bounce:)`.
