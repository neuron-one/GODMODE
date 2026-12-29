# Component recipes (web)

Start from the recipe, adapt to the project's tokens. Curves are the tokens from SKILL.md section 3. Every recipe also needs the reduced-motion form from `state-recipes.md`.

## Contents

- Button press
- Dropdown, popover, menu, select
- Tooltip
- Modal
- Drawer / sheet
- Toast
- Accordion / collapse
- Stagger a group entrance
- Hold to confirm
- Tab indicator with a color transition
- Scroll reveal
- Masking a crossfade that won't settle
- Programmatic, without a library

## Button press

Any pressable element. Instant feedback that the interface heard the user.

```css
.button {
  transition: transform 160ms var(--ease-out);
}

.button:active:not(:disabled) {
  transform: scale(0.97);
}
```

`scale()` scales children too - the label and icons come along, which is what makes it read as a physical press.

No hover gating needed here: `:active` is a real press on touch. Gate any `:hover` styling separately.

## Dropdown, popover, menu, select

Scales out of its trigger, not out of thin air.

```css
.popover {
  transform-origin: var(--transform-origin); /* Base UI supplies this */
  transition:
    opacity 200ms var(--ease-out),
    transform 200ms var(--ease-out);
}

.popover[data-starting-style],
.popover[data-ending-style] {
  opacity: 0;
  transform: scale(0.96);
}
```

The selectors above are Base UI. Radix has other hooks: `[data-state="open"]` and `[data-state="closed"]`, origin `var(--radix-dropdown-menu-content-transform-origin)`, and it waits only for a CSS **animation** before unmounting, so the exit there is a short keyframe. The project's version decides, check its docs. Without a library, set the side the trigger is on (`top left`).

The `transform-origin` is the whole point - the panel should look like it came out of the thing you clicked.

## Tooltip

Same shape as a popover, faster, plus the detail most implementations miss.

```css
.tooltip {
  transform-origin: var(--transform-origin);
  transition:
    transform 125ms var(--ease-out),
    opacity 125ms var(--ease-out);
}

.tooltip[data-starting-style],
.tooltip[data-ending-style] {
  opacity: 0;
  transform: scale(0.97);
}

/* Once one tooltip is open, neighbours open instantly */
.tooltip[data-instant] {
  transition-duration: 0ms;
}
```

`data-instant` works only when the tooltips share one `Tooltip.Provider`. The initial delay prevents accidental activation. After that, skipping both the delay and the animation makes the whole toolbar feel faster.

## Modal

The one popover that stays centered.

```css
.modal {
  transform-origin: center; /* not anchored to a trigger */
  transition:
    opacity 250ms var(--ease-out),
    transform 250ms var(--ease-out);
}

.modal[data-starting-style],
.modal[data-ending-style] {
  opacity: 0;
  transform: scale(0.98);
}

.backdrop {
  transition: opacity 250ms var(--ease-out);
}

.backdrop[data-starting-style],
.backdrop[data-ending-style] {
  opacity: 0;
}

.modal[data-ending-style],
.backdrop[data-ending-style] {
  transition-duration: 170ms;
}
```

The backdrop fades alongside, so they read as one surface. Closing is shorter.

## Drawer / sheet

```css
.drawer {
  transform: translateY(0);
  transition: transform 500ms var(--ease-drawer);
}

.drawer[data-closed] {
  transform: translateY(100%);
  transition-duration: 320ms;
}
```

Add drag and it becomes a gesture problem - see `gestures.md`.

## Toast

```css
.toast {
  opacity: 1;
  transform: translateY(0);
  transition:
    opacity 400ms ease,
    transform 400ms ease;

  @starting-style {
    opacity: 0;
    transform: translateY(100%);
  }
}
```

- `ease` rather than `ease-out`, slightly slower than typical UI: Sonner reads as elegant partly because its motion is tuned to the component's personality rather than to the generic UI budget.
- If `@starting-style` isn't available, fall back to the mount flag:

```jsx
useEffect(() => { setMounted(true); }, []);
// <div data-mounted={mounted}>
```

When toasts stack and the list reflows, the opacity change has to work against the height change. There's no formula for that pair - adjust until it feels right, then check it again the next day.

## Accordion / collapse

```css
.content {
  overflow: hidden;
  transition:
    height 200ms var(--ease-out),
    opacity 200ms var(--ease-out);
}
```

Keep it short - this is one of the few animations that costs layout on every frame, so a long duration is expensive as well as sluggish. Without a library, the grid trick needs no measuring and reverses halfway:

```css
.panel { display: grid; grid-template-rows: 0fr; transition: grid-template-rows 200ms var(--ease-out); }
.panel[data-open] { grid-template-rows: 1fr; }
.panel > * { min-height: 0; overflow: hidden; }
```

A closed panel also needs `inert` or `visibility: hidden`, or its links still take focus. Headless primitives supply the height as a variable. Measured height in Motion: `state-recipes.md`.

## Stagger a group entrance

For a list or grid the user sees occasionally - not for a list they scroll past all day. For group entrances, follow `groups.md` (one entrance per container, non-uniform delays).

```css
.item { animation: item-in 300ms var(--ease-out) both; }
.item:nth-child(2) { animation-delay: 50ms; }
.item:nth-child(3) { animation-delay: 90ms; }
.item:nth-child(n + 4) { animation-delay: 120ms; }

/* Hidden state only inside `from`: if the animation never runs, the item is visible */
@keyframes item-in {
  from { opacity: 0; transform: translateY(8px); }
}
```

Stagger is decorative - it must never block interaction while it plays.

## Hold to confirm

For destructive actions where a plain click is too easy to fire by accident.

```css
.overlay {
  clip-path: inset(0 100% 0 0);
  transition: clip-path 200ms var(--ease-out); /* release: snappy */
}

.button[data-holding] .overlay {
  clip-path: inset(0 0 0 0);
  transition: clip-path 2s linear;             /* press: slow and deliberate */
}

.button[data-holding] {
  transform: scale(0.97);
}
```

`linear` is correct here - the fill is a progress indicator, and progress shouldn't ease. Undo or an ordinary confirmation comes first; this is for the rare case where neither fits. `:active` does not cover the keyboard, so `data-holding` is set from JavaScript on pointer and on Enter or Space. The full bar only **arms** the action. It commits on release inside the button and is dropped when the pointer leaves, is cancelled, focus is lost or Escape is pressed. Offer an ordinary confirmation for people who cannot hold.

## Tab indicator with a color transition

Timing individual color transitions across a tab list never quite lands. Clip instead.

Duplicate the tab list. Give the copy `aria-hidden="true"`, `inert` and `pointer-events: none`. Style it as the active state - different background, different text color. Clip the copy so only the active tab shows, and animate the clip on change:

```css
.tabs-active-copy {
  clip-path: inset(0 60% 0 20%); /* driven by the active tab's position */
  transition: clip-path 250ms var(--ease-in-out);
}
```

The text and background change together, in perfect sync, because they're one element being revealed rather than two colors being interpolated.

## Scroll reveal

Marketing surfaces only. Don't do this to functional UI a user visits daily.

```css
/* Hidden only when the script has marked the page as able to reveal */
.js .reveal { clip-path: inset(0 0 100% 0); transition: clip-path 600ms var(--ease-in-out); }
.js .reveal[data-visible] { clip-path: inset(0); }
@media (prefers-reduced-motion: reduce) { .js .reveal { clip-path: none; transition: none; } }
```

Trigger with `IntersectionObserver`, or Motion's `useInView` with `{ once: true, margin: "-100px" }`. Observe a wrapper: a fully clipped element may never count as visible. One reveal per page or two, not every section. Fire it once - re-animating on every scroll-by is an interface fighting its reader.

## Masking a crossfade that won't settle

When two states overlap visibly during a transition and no amount of easing or duration tuning fixes it, blur the seam:

```css
.content {
  transition:
    filter 200ms ease,
    opacity 200ms ease;
}

.content.transitioning {
  filter: blur(2px);
  opacity: 0.7;
}
```

Without blur the eye reads two distinct objects swapping. Blur blends them into one perceived transformation. Keep it under 20px - heavy blur is expensive, especially in Safari.

## Programmatic, without a library

When the motion needs JS control but not a dependency, WAAPI gives you CSS-grade performance. To reverse halfway, keep the animation object and call `reverse()`:

```js
const move = element.animate(
  [{ clipPath: 'inset(0 0 100% 0)' }, { clipPath: 'inset(0 0 0 0)' }],
  { duration: 600, fill: 'both', easing: 'cubic-bezier(0.77, 0, 0.175, 1)' }
);
// Later, at any moment: move.reverse()
move.onfinish = () => { element.hidden = move.playbackRate < 0; move.commitStyles(); move.cancel(); };
```

`commitStyles` + `cancel` leave the final state in styles, so a finished animation stops overriding them. No bundle cost.
