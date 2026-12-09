---
name: apple-motion
description: This skill should be used when building or reviewing gesture-driven motion — button press states, dragging past a boundary (rubber-banding), snap-back, button-to-sheet morphs, spring tuning — in SwiftUI, UIKit, React (framer-motion / Motion, react-spring) or CSS, or when the user asks for Apple-style, iOS-feel or spring-based animation ("make this button feel like iOS", "add a press animation", "rubber-band this sheet", "convert this spring to stiffness and damping"). Not for page transitions unrelated to a gesture, loading spinners, or video.
---

# Apple-style motion

Motion should feel like a physical extension of the user's hand: it answers instantly, can be interrupted or reversed at any moment, never blocks the action, and settles with springs rather than fixed-duration curves.

## Workflow

1. **Classify the interaction**: button press, boundary drag, release/snap-back, or morph. Pick the token in `references/tokens.md`.
2. **Size it**: compute press scale from the element's real width (`python3 ${CLAUDE_PLUGIN_ROOT}/skills/apple-motion/scripts/motion.py scale <width>`) rather than using a fixed 0.95.
3. **Translate to the platform**: use `references/platforms.md`. For web, convert duration/bounce to stiffness/damping with `python3 ${CLAUDE_PLUGIN_ROOT}/skills/apple-motion/scripts/motion.py spring <duration> <bounce>` (also prints a CSS `linear()` easing for CSS-only code).
4. **Check against the rules** below before finishing.

## Rules (non-negotiable)

- Feedback starts on **touch-down** (`pointerdown`, `onPressIn`, `.touchDown`), never on release.
- Press-in is **critically damped** (bounce 0). Bounce, if any, happens only on release.
- Press and release use **different springs**: press is faster (≈0.15s), release is the token's spring.
- Never use fixed-duration easing (`ease-out 300ms`) for anything tied to a gesture. Use springs.
- Animations are **interruptible**: a new press or grab starts from the current value and velocity, never jumps back to 1.0.
- On gesture release, **hand off finger velocity** to the spring.
- **Never gate the action on the animation.** The action fires on release; motion finishes alongside it.
- Dragging outside the hit area (plus a slop margin) **cancels**: animate back to rest without firing.
- Past a boundary, **rubber-band** (diminishing displacement), then snap back with a non-bouncing spring (bounce up to 0.15 only after a flick).
- Morphs **originate from the trigger's frame**; don't fade in from nowhere.
- Honor **Reduce Motion** (`accessibilityReduceMotion`, `prefers-reduced-motion`): replace scale/travel with an opacity or highlight change.

## References

- `references/principles.md`: the why behind each rule, with do/don't examples.
- `references/tokens.md`: literal values per use case and which are Apple-documented vs heuristic.
- `references/platforms.md`: conversion formulas and code patterns per framework.
- `${CLAUDE_PLUGIN_ROOT}/skills/apple-motion/assets/motion-demo.html`: a dependency-free page that runs every token on its real interaction (five press presets, including morph, which opens a panel from the button, and a rubber-band drag with snap-back). It follows the rules above, Reduce Motion included. Copy it into the project or open it directly to feel a token before or after tuning.
- `${CLAUDE_PLUGIN_ROOT}/skills/apple-motion/scripts/motion.py`: spring conversion, press scale, rubber-band offset, CSS `linear()` generation. Standard library only. Run it with no arguments for usage.
