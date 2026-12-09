# Platform translation

## Conversion (Apple model, mass = 1)

```
stiffness k  = (2π / duration)²
dampingRatio ζ = 1 − bounce            (bounce ≥ 0)
               = 1 / (1 + bounce)      (bounce < 0)
damping c    = 4π·ζ / duration          (= 2ζ√k)
```

Check: `Spring(duration: 0.5, bounce: 0.3)` → stiffness 157.9, damping 17.6 (Apple docs).
Note: the damping formula printed in the WWDC23 session's code listing is wrong; the version above matches Apple's `Spring` type.

Run `python3 scripts/motion.py spring 0.25 0.1` to get values plus a CSS `linear()` curve.

## SwiftUI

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
                       ? .spring(duration: 0.15, bounce: 0)   // press-in
                       : release,                              // release
                       value: configuration.isPressed)
    }
}
```
`ButtonStyle` already gives touch-down state, drag-out cancel, and fire-on-release.
Haptics: `.sensoryFeedback(.impact(weight: .light), trigger: tapCount)` on commit.

## UIKit

```swift
UIView.animate(springDuration: 0.15, bounce: 0, initialSpringVelocity: 0,
               options: [.allowUserInteraction, .beginFromCurrentState]) {
    view.transform = .init(scaleX: s, y: s)
}
// release: springDuration 0.30, bounce 0.10
```
Use `.touchDown` for press, `.touchUpInside` for action, `.touchDragExit` / `.touchCancel` for cancel. For gesture releases, pass `initialSpringVelocity = gestureVelocity / remainingDistance`. `UIViewPropertyAnimator` + `UISpringTimingParameters(duration:bounce:)` when you need to scrub or reverse.

## React + Motion (framer-motion)

```tsx
const press   = { type: "spring", stiffness: 1755, damping: 83.8, mass: 1 }; // 0.15 · 0
const release = { type: "spring", stiffness: 439,  damping: 37.7, mass: 1 }; // 0.30 · 0.10

<motion.button
  whileTap={{ scale: 0.96, opacity: 0.8, transition: press }}
  transition={release}
/>
```
`whileTap` starts on pointer-down, cancels on drag-out, and retargets from the live value. Wrap with `<MotionConfig reducedMotion="user">` to honor Reduce Motion. For drag release, Motion passes gesture velocity into springs automatically.

## React Spring

`config: { mass: 1, tension: k, friction: c }`, where tension = stiffness and friction = damping from the script.

## Plain CSS

CSS has no springs; approximate with `linear()` from the script (zero initial velocity only, so not interruptible with velocity):

```css
/* --spring-press:   `motion.py spring 0.15 0`   -> 221ms linear(...) */
/* --spring-release: `motion.py spring 0.30 0.1` -> 400ms linear(...) */
.btn { transition: transform 400ms var(--spring-release); }
.btn:active { transform: scale(0.96); transition: transform 221ms var(--spring-press); }
@media (prefers-reduced-motion: reduce) {
  .btn:active { transform: none; opacity: .8; }
}
```
`:active` fires on pointer-down in most browsers; on iOS Safari add a no-op `touchstart` listener so it fires. Prefer a JS spring when interruptibility or velocity handoff matters.

## Rubber band (any platform)

```js
const rubber = (x, d, c = 0.55) => (1 - 1 / ((x * c) / d + 1)) * d;
// apply only to the part of the drag beyond the limit; keep the sign of x
```
