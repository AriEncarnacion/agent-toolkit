# apple-motion

Apple-style interaction motion for Claude Code. Distilled from WWDC18 "Designing Fluid
Interfaces", WWDC23 "Animate with Springs" and the HIG: feedback on touch-down, reversible and
interruptible presses, actions never gated on animation, rubber-banding past a boundary, and
springs (duration + bounce) instead of fixed-duration easing.

## Installation

```
/plugin install apple-motion@agent-toolkit
```

## Usage

The skill triggers on its own when building or reviewing press states, gesture feedback,
springs or easing, or when asked directly:

```
Add an iOS-style press animation to this button.
Rubber-band the bottom sheet when it's dragged past the top.
Convert duration 0.3, bounce 0.1 to Framer Motion stiffness and damping.
```

It does not trigger for page transitions unrelated to a gesture, loading spinners, or video.

## What's inside

| Path | Contents |
| --- | --- |
| `skills/apple-motion/SKILL.md` | Workflow and the non-negotiable rules |
| `skills/apple-motion/references/principles.md` | Why each rule exists, with do/don't |
| `skills/apple-motion/references/tokens.md` | `press.utility`, `press.primary`, `press.expressive`, `press.card`, `press.morph`, `snapback`, rubber-band; each marked Apple-documented, observed or heuristic |
| `skills/apple-motion/references/platforms.md` | Conversion formulas and patterns for SwiftUI, UIKit, Motion, React Spring, CSS |
| `skills/apple-motion/scripts/motion.py` | `spring <duration> <bounce>`, `scale <width> [inset]`, `rubber <x> <dimension> [c]` |
| `skills/apple-motion/assets/motion-demo.html` | Unstyled page running every token on its real interaction, honoring Reduce Motion |

## Tokens

| Token | Scale | Press-in | Release |
| --- | --- | --- | --- |
| `press.utility` | 0.97 | 0.15 · 0 | 0.25 · 0 |
| `press.primary` | 0.96 | 0.15 · 0 | 0.30 · 0.10 |
| `press.expressive` | 0.92 | 0.15 · 0 | 0.35 · 0.25 |
| `press.card` | 0.98 | 0.15 · 0 | 0.35 · 0 |
| `press.morph` | 0.96 | 0.15 · 0 | 0.40 · 0.10 |
| `snapback` | — | — | 0.40 · 0 |

Springs are Apple `duration · bounce`. Scale comes from the element's width when known:
`(W − 2·Δp) / W`, clamped to 0.90–0.98.

## Calculator

```
$ python3 skills/apple-motion/scripts/motion.py spring 0.3 0.1
duration 0.3s  bounce 0.1
mass 1  stiffness 438.6  damping 37.70  dampingRatio 0.900
settles (0.1%) in 400ms  overshoot 0.2%
...
```

The remaining lines are Motion and React Spring configs and a CSS `linear()` curve. Run it with no
arguments for usage. Standard library only.

## Tests

```
python3 -m unittest discover plugins/apple-motion/tests
```
