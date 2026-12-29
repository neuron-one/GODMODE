# Gestures: drag, swipe, sheets, springs with velocity

Web. For React Native use `mobile-app.md`, the ideas are the same.

## Contents

- Library or own code
- The two phases
- Release: where it goes and how
- Formulas
- Plain JavaScript drawer
- Motion: drawer, snapping row, actions revealed by distance
- Edge-attached sheet without springs
- Linked values
- Taps, holds, axis locks
- Sound and haptics
- Reduced motion and access
- Checklist

## Library or own code

A sheet done right means momentum, a linked backdrop, focus trap, Escape and scroll handling: weeks of edge cases. For a drawer or sheet default to Base UI Drawer (`@base-ui/react/drawer`). Keep Vaul or another library the project already uses. Write your own only for gestures no library covers.

## The two phases

```
Pointer down -> TRACK. Position = finger, 1:1. No easing, no duration, no spring.
Pointer up   -> RELEASE. Physics finishes: a spring that starts at the finger's speed.
```

**Track**

- Respect the point where it was grabbed: keep the offset, do not snap the centre to the finger.
- `setPointerCapture` on start, ignore extra touches, keep the last 80-100ms of positions with time for the speed.
- Remember the active `pointerId` and compare every event with it. A second finger on the same element gets its own capture.
- A drag from a handle starts at once. A drag on a surface that also scrolls or taps commits to a direction after about 10px, then holds that axis; until then nothing moves.
- Write `transform` on the element itself, or a motion value. No React state per move, no CSS variable on a parent: it restyles every child, and the drag gets slower as the list grows.
- Past an edge it resists (rubber band), never stops dead.
- On a new grab, stop the running animation and continue from the live on-screen position.

**Release**

- Hand over the speed. The object leaves the finger as fast as the finger moved.
- Distance **or** speed decides. A short flick is enough.
- A bounce belongs only here, 0.1-0.2, because force was applied. The same panel closed by a button gets none.
- A return to place is quick, 0.3-0.4s.
- It leaves in the direction it came from.
- **Cancelled is not released.** On `pointercancel` or lost capture return to the last stop and commit nothing.

## Release: where it goes and how

Do not measure from the point of release. Project where it would come to rest, then take the nearest stop.

| Case | Decision |
| --- | --- |
| Sheet with one stop | close if the projected position passes 50% of its height |
| Sheet with several stops | nearest stop to the projected position |
| Toast, small card | distance threshold or speed above 0.11 px/ms (110 px/s) |
| Large panel without projection | 40-50% of the way or speed above 500 px/s |
| Row that opens actions | nearest stop, `dragMomentum={false}`, threshold half the way |

Small light things leave more easily than large ones: hence two speeds.

## Formulas

```js
// Where a flick would come to rest. velocity in px/s; 0.998 as scrolling, 0.99 shorter
const project = (velocity, d = 0.998) => (velocity / 1000) * d / (1 - d);

// Resistance past an edge: the further, the less it follows
const rubberband = (over, size, c = 0.55) =>
  (over * size * c) / (size + c * Math.abs(over));

// For spring APIs that want relative speed. Motion takes px/s as is
const relativeVelocity = (velocity, from, to) => velocity / (to - from || 1);
```

With 0.998 a speed of 1000 px/s carries about 500px.

| Spring | damping ratio | response |
| --- | --- | --- |
| Move, reposition | 1.0 | 0.4 |
| Rotate | 0.8 | 0.4 |
| Drawer, sheet | 0.8 after a throw, 1.0 from a button | 0.3 |

**In Motion a spring given as `duration` + `bounce` drops the release speed** (measured on 15.0.3: same curve at 0 and 1500 px/s). After a gesture use stiffness and damping:

```js
const afterThrow = (response, ratio, velocity) => {
  const w = (2 * Math.PI) / response;
  return { type: "spring", mass: 1, stiffness: w * w, damping: 2 * ratio * w, velocity };
};
```

`duration` + `bounce` stays right for everything without a finger. X and Y get separate springs.

## Plain JavaScript drawer

No library, speed preserved, can be caught again in flight, tested with a second finger, cancellation, a pause before release and a re-grab past the edge. `project` is from Formulas. The drag starts on a handle, so the body scrolls normally:

```js
export function dragToClose(sheet, handle, { onClose }) {
  let y = 0, startY = 0, base = 0, raf = 0, id = null, lastMove = 0, trail = [];
  const height = () => sheet.offsetHeight;
  const reduced = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
  const paint = (next) => { y = next; sheet.style.transform = `translateY(${y}px)`; };

  const resist = (o, d, c = 0.55) => (o * d * c) / (d + c * Math.abs(o));
  // Back from the drawn position to the finger's, so a second grab does not resist twice
  const unresist = (p, d, c = 0.55) => (p >= 0 ? p : (p * d) / (c * (d - Math.abs(p))));

  function spring(to, v, { ratio, response }, done) {
    const w = (2 * Math.PI) / response;
    let last = performance.now();
    cancelAnimationFrame(raf);
    const step = (now) => {
      let dt = Math.min(Math.max(now - last, 0) / 1000, 0.032), p = y;
      last = now;
      for (; dt > 0; dt -= 0.004) {
        const h = Math.min(dt, 0.004);
        v += (-w * w * (p - to) - 2 * ratio * w * v) * h;
        p += v * h;
      }
      if (Math.abs(p - to) < 0.5 && Math.abs(v) < 5) { paint(to); done?.(); return; }
      paint(p);
      raf = requestAnimationFrame(step);
    };
    raf = requestAnimationFrame(step);
  }

  const sample = (e) => {
    trail.push({ y: e.clientY, t: e.timeStamp });
    trail = trail.filter((s) => e.timeStamp - s.t < 100);
  };
  function speed(e) {
    if (e.timeStamp - lastMove > 50) return 0;   // held still before letting go: no throw
    const a = trail[0], b = trail.at(-1);
    return b.t > a.t ? ((b.y - a.y) / (b.t - a.t)) * 1000 : 0;
  }

  function down(e) {
    if (id !== null || e.button !== 0) return;   // one finger owns the drag
    id = e.pointerId;
    handle.setPointerCapture(id);
    cancelAnimationFrame(raf);                    // catch it where it is
    startY = e.clientY; base = unresist(y, height()); lastMove = e.timeStamp; trail = [];
    sample(e);
  }
  function move(e) {
    if (e.pointerId !== id) return;
    if (e.clientY !== trail.at(-1).y) lastMove = e.timeStamp;
    sample(e);
    const next = base + e.clientY - startY;
    paint(next >= 0 ? next : reduced() ? 0 : resist(next, height()));
  }
  function up(e) {
    if (e.pointerId !== id) return;
    id = null;
    sample(e);
    const v = speed(e), still = reduced();
    const close = y + (still ? 0 : project(v)) > height() / 2;
    if (still) { paint(close ? height() : 0); if (close) onClose(); return; }
    if (close) spring(height(), v, { ratio: 1, response: 0.3 }, onClose);
    else spring(0, v, { ratio: 0.8, response: 0.3 });
  }
  function abort(e) {                             // the system took the finger: nothing is committed
    if (e.pointerId !== id) return;
    id = null;
    if (reduced()) paint(0); else spring(0, 0, { ratio: 1, response: 0.3 });
  }

  const on = { pointerdown: down, pointermove: move, pointerup: up, pointercancel: abort, lostpointercapture: abort };
  for (const k in on) handle.addEventListener(k, on[k]);
  return () => { cancelAnimationFrame(raf); for (const k in on) handle.removeEventListener(k, on[k]); };
}
```

```css
.drawer-handle { touch-action: none; min-block-size: 44px; }
.drawer-body { overflow-y: auto; overscroll-behavior: contain; }
```

Escape and a visible close button are still required.

**Focus scrolls a sheet that starts off screen.** `showModal()` and `focus()` land on a button that is still below the edge, the browser scrolls its container to it, and the top of the sheet ends up cut off. The container (often the `<dialog>` itself) gets `overflow: clip`; `hidden` does not help, it can still be scrolled. Your own calls use `focus({ preventScroll: true })`.

## Motion: drawer, snapping row, actions revealed by distance

```jsx
const y = useMotionValue(0);
const overlay = useTransform(y, [0, height], [1, 0]);

<motion.div
  drag="y" style={{ y }}
  dragConstraints={{ top: 0, bottom: 0 }} dragElastic={{ top: 0.1, bottom: 1 }} dragMomentum={false}
  onDragEnd={(_, info) => {
    const v = info.velocity.y;
    if (y.get() + project(v) > height / 2)
      animate(y, height, afterThrow(0.3, 1, v)).then(onClose);
    else animate(y, 0, afterThrow(0.35, 0.85, v));
  }}
/>
```

A row with stops: `drag="x"`, `dragConstraints` at the outermost stops, `dragElastic={0.05}`, `dragMomentum={false}`, on release `animate` to the nearest stop with `afterThrow(0.35, 1, v)`. Clip the container with `overflow: clip`.

Actions behind a row appear one by one as it passes each one's own threshold. Keep the count of visible actions in state, never the raw offset. A hidden action gets `inert`: at opacity 0 it still takes focus and clicks.

| Prop | Worth knowing |
| --- | --- |
| `whileTap` | Also fires on Enter |
| `whileHover` | Ignores touch |
| `onPan` | Starts after 3px |
| `dragMomentum` | On by default: right for a thrown card, wrong for repositioning |

## Edge-attached sheet without springs

`cubic-bezier(0.32, 0.72, 0, 1)` over 500ms: very steep at first, so it feels quick and lands softly. A small floating drawer that does not touch the edge takes 200ms with `cubic-bezier(0.165, 0.84, 0.44, 1)`. Height changes and content inside use the same timing family.

While the finger is down the transition is off: Base UI `.DrawerPopup[data-swiping] { transition: none; }`. Buttons inside carry `data-base-ui-swipe-ignore` (`="x"` on a horizontal strip), in Vaul `data-vaul-no-drag`.

## Linked values

The backdrop, the page behind and the handle are computed from the position of the sheet, never animated on their own. One source of truth stays right when the finger changes its mind. In between, the picture hints at where it is going.

## Taps, holds, axis locks

- Highlight on press down, act on release. Dragging away cancels, back restores.
- Double tap delays every single tap: only where it is really needed.
- Hold to confirm: linear fill while holding, 200ms ease-out back on release. The full bar arms the action, release inside the button commits it.
- `touch-action: pan-y` for a horizontal drag, `pan-x` for a vertical one, `none` where the element owns both.
- Targets at least 44x44px; grow the hit area with a pseudo-element.

## Sound and haptics

On the same frame as the visible event, matching its weight, only for a step, a snap, a commit, success or failure. Never the only signal.

## Reduced motion and access

Tracking stays: the person makes that motion. Throws, bounce and rubber effects go; settle at once or with a short fade. Every drag has a single-pointer alternative (button, menu) and works from the keyboard.

## Checklist

1. Grab off-centre: no jump.
2. Flick a short way: it goes. Drag far and hold still: it goes by position only.
3. Catch it in flight and send it back.
4. Pull past the edge: it resists.
5. Second finger: nothing jumps. A system gesture or a call halfway: nothing is committed.
6. Scroll inside: the page and the sheet do not fight.
7. A real phone, 120Hz if possible.
