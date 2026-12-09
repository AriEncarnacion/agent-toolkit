# Platform translation

## Conversion (Apple model, mass = 1)

```
stiffness k  = (2π / duration)²
dampingRatio ζ = 1 − bounce            (bounce ≥ 0)
               = 1 / (1 + bounce)      (bounce < 0)
damping c    = 4π·ζ / duration          (= 2ζ√k)
```

Check: `Spring(duration: 0.5, bounce: 0.3)` → stiffness 157.9, damping 17.6 (Apple docs).
Some transcriptions of the WWDC23 "Animate with Springs" code listing show a different damping formula; the version above reproduces the values Apple's `Spring` type reports.

To get the values plus a CSS `linear()` curve, run:

```
python3 ${CLAUDE_PLUGIN_ROOT}/skills/apple-motion/scripts/motion.py spring 0.25 0.1
```

Valid input: duration > 0, −1 < bounce < 1.

## SwiftUI

iOS 17+ (`.spring(duration:bounce:)`, `.sensoryFeedback`):

```swift
struct PressStyle: ButtonStyle {
    var scale: CGFloat = 0.96
    var release: Animation = .spring(duration: 0.30, bounce: 0.10)
    @Environment(\.accessibilityReduceMotion) private var reduceMotion

    func makeBody(configuration: Configuration) -> some View {
        configuration.label
            .scaleEffect(configuration.isPressed && !reduceMotion ? scale : 1)
            .opacity(configuration.isPressed ? 0.8 : 1)
            .animation(configuration.isPressed
                       ? .spring(duration: 0.15, bounce: 0)
                       : release,
                       value: configuration.isPressed)
    }
}
```
The first spring is the press-in, the second the release.
`ButtonStyle` already gives touch-down state, drag-out cancel, and fire-on-release.
Haptics: `.sensoryFeedback(.impact(weight: .light), trigger: tapCount)` on commit.

iOS 13–16: `.spring(response: duration, dampingFraction: 1 - bounce)` is the same spring for bounce ≥ 0. For haptics use `UIImpactFeedbackGenerator(style: .light).impactOccurred()` on commit.

## UIKit

iOS 17+:

```swift
UIView.animate(springDuration: 0.15, bounce: 0, initialSpringVelocity: 0,
               options: [.allowUserInteraction, .beginFromCurrentState]) {
    view.transform = .init(scaleX: s, y: s)
}
```
Release uses `springDuration: 0.30, bounce: 0.10`.
Use `.touchDown` for press, `.touchUpInside` for action, `.touchDragExit` / `.touchCancel` for cancel. For gesture releases, pass `initialSpringVelocity = gestureVelocity / remainingDistance`. To scrub or reverse, use `UIViewPropertyAnimator` with `UISpringTimingParameters(duration:bounce:)`.

Before iOS 17: `UISpringTimingParameters(mass: 1, stiffness: k, damping: c, initialVelocity: v)` with `k` and `c` from the script.

## React + Motion (framer-motion)

Values from `motion.py spring 0.15 0` (press) and `motion.py spring 0.30 0.1` (release):

```tsx
import { motion, MotionConfig } from "motion/react";

const press   = { type: "spring", stiffness: 1755, damping: 83.8, mass: 1 };
const release = { type: "spring", stiffness: 439,  damping: 37.7, mass: 1 };

<MotionConfig reducedMotion="user">
  <motion.button
    whileTap={{ scale: 0.96, opacity: 0.8, transition: press }}
    transition={release}
  />
</MotionConfig>
```
`whileTap` starts on pointer-down, cancels on drag-out, and retargets from the live value. `reducedMotion="user"` honors Reduce Motion. For drag release, Motion passes gesture velocity into springs automatically. Older projects import from `framer-motion` instead of `motion/react`.

Motion also accepts `{ type: "spring", visualDuration, bounce }`. Its mapping is not documented as Apple's, so use the stiffness and damping from the script when the numbers must match iOS.

## React Spring

`config: { mass: 1, tension: k, friction: c }`, where tension = stiffness and friction = damping from the script.

## Plain CSS

CSS has no springs. Approximate them with the `linear()` curve the script prints. It assumes zero initial velocity, so it cannot hand off velocity or retarget mid-flight. The durations below (221ms, 400ms) are the script's settle times, not Apple's `duration`; keep them as printed.

```css
:root {
  --spring-press:   linear(/* from: motion.py spring 0.15 0 */);
  --spring-release: linear(/* from: motion.py spring 0.30 0.1 */);
}
.btn { transition: transform 400ms var(--spring-release, ease-out); }
.btn:active { transform: scale(0.96); transition: transform 221ms var(--spring-press, ease-out); }
@media (prefers-reduced-motion: reduce) {
  .btn:active { transform: none; opacity: .8; }
}
```
Paste the full `linear(...)` value from the script's `css:` line into each custom property. `linear()` needs Chrome 113+, Firefox 112+ or Safari 17.2+; older browsers fall back to `ease-out` through the `var()` default, provided the custom property is left unset there (wrap the `:root` block in `@supports (transition-timing-function: linear(0, 1))`).

`:active` fires on pointer-down in most browsers; on iOS Safari add a no-op `touchstart` listener so it fires. Prefer a JS spring when interruptibility or velocity handoff matters.

## Rubber band (any platform)

```js
const rubber = (x, d, c = 0.55) =>
  Math.sign(x) * (1 - 1 / ((Math.abs(x) * c) / d + 1)) * d;
```
Apply it only to the part of the drag beyond the limit. `x` is that overshoot (either sign), `d` the container dimension along the drag axis.
