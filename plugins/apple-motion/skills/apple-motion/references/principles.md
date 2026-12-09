# Principles

Sources: WWDC18 "Designing Fluid Interfaces", WWDC23 "Animate with Springs", Apple HIG (Buttons, Motion, Accessibility). Items marked *(added)* come from the HIG rather than the two WWDC sessions.

## Button press

### 1. Instant feedback on touch-down
The button reacts the moment the finger lands. Waiting for touch-up makes the UI feel laggy.
- Do: compress scale slightly and dim/tint on `pointerdown`.
- Don't: start the press animation in `onClick` / `.onTapGesture`.

### 2. Reversible ("gestures in parallel with thought")
Touch-down is a preview; lifting inside the hit area commits. Users can change their mind.
- Do: cancel and spring back if the finger leaves the hit area plus a slop margin (Apple uses a generous one; ~20–70pt beyond the bounds is typical).
- Don't: fire the action on touch-down for anything destructive or navigational.

### 3. Interruptible
Springs compute state each frame, so a new input redirects from the live value and velocity.
- Do: let rapid taps retarget the running spring.
- Don't: reset to 1.0 before animating, or queue animations.

### 4. Non-blocking
Motion never delays the action or locks input.
- Do: fire the handler on release immediately; let the rebound play alongside.
- Don't: `await` an animation before navigating or submitting.

### 5. Spatial continuity
Things that expand from a button grow out of its frame and collapse back into it.
- Do: matched-geometry / shared-layout transitions.
- Don't: crossfade a sheet in from the center of the screen.

### 6. Multimodal harmony
Haptics and sound fire on the same frame as the visual event (e.g. on commit), never offset.

### 7. Asymmetry
Press-in is fast and critically damped (a button should never bounce against the finger). Release uses the softer token spring and may carry slight bounce.

### 8. Reduce Motion *(added)*
When the user asks for less motion, drop scale and travel; keep a non-motion state change (opacity, highlight) so feedback still exists.

## Dragging past a boundary

### 9. Rubber-banding during the drag
Past the limit, displacement shrinks progressively; it never stops dead (feels broken) and never tracks 1:1 (hides the limit).

### 10. Spring snap-back on release
Inherit release velocity and use a critically damped spring (bounce 0), so it returns without overshooting into the other direction. Allow up to bounce 0.15 only when the release was a flick; that adds a small, intentional overshoot.

### 11. Grabbable mid-return
The user can catch the element during snap-back and regain control with no jump.

## Choosing bounce
Bounce is a tool for personality, not the reason to use springs. Default to bounce 0. Add bounce only where the moment is playful or celebratory (like, play/pause, a game) or when the gesture itself had momentum (a flick).
