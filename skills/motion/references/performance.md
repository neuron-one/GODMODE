# Performance: every frame in time

## Contents

- Rules
- Symptoms
- What is animated
- Where it runs
- Traps that look correct
- `will-change`
- Motion in parts
- How to diagnose
- Report

## Rules

1. Name the cause before changing code. "Added `will-change`, seems smoother" is not a diagnosis.
2. Smooth on the developer's machine proves nothing. The bar is a mid-range phone: 16.7ms per frame at 60Hz, 8ms at 120Hz.
3. Say what was read from code and what was measured.

## Symptoms

| Seen | Do |
| --- | --- |
| Stutters | `transform` / `opacity` instead of `width`, `height`, `top`, `margin` |
| Shadow animation is choppy | Fade a second pre-shadowed layer, or `filter: drop-shadow()` and measure |
| Only during navigation or loading | CSS or WAAPI instead of JavaScript per frame |
| Motion `x` / `y` drops frames | motion 14.2+, or a full `transform` string |
| Own React animation drops frames | `ref.current.style` or a motion value, no state per frame |
| Slower as the list grows | An inherited CSS variable changes each frame: set `transform` directly |
| Blur lags, mostly Safari | Animated blur 2-5px, never above 20px |
| Unexpected things animate | Name the properties instead of `all` |
| Shifts 1-2px at the start or end | `will-change: transform` on that element |

## What is animated

| Cost | Properties |
| --- | --- |
| Composite only | `transform`, `translate`, `scale`, `rotate`, `opacity` |
| Paint each frame | `box-shadow`, `border-radius`, `color`, `background`; often `filter` and `clip-path` |
| Layout each frame | `width`, `height`, `padding`, `margin`, `top`, `left`, `border-width` |

Move with `translate`, not `top`. Grow with `scale`, not `width`, when children may scale too. A sidebar that animates `margin-left` lays out the whole page beside it on every frame. Closing: `pointer-events: none` at once, `visibility: hidden` when the fade ends. An absolute element without children may animate `width`: the layout pass stays small and the corners stay round, but it is still a layout pass on every frame.

Percentages in `translate` are correct for unknown sizes, even where a browser does not accelerate them.

## Where it runs

| Driver | Thread |
| --- | --- |
| `requestAnimationFrame`, GSAP, Motion layout animations, `onUpdate`, `useTransform`, drag | Main |
| CSS transitions and keyframes, WAAPI, Motion on `transform`, `opacity`, `clip-path`, `filter` | Can leave the main thread |

A shared-layout tab indicator that runs exactly while the next page loads will drop frames. The same thing in CSS usually keeps going, because the browser can run it without the main thread. So: CSS for simple motion and anything during loading, Motion for springs, exits, layout and gestures.

## Traps that look correct

- `--swipe: 120px` on a parent read by `translateY(var(--swipe))` in children: every descendant is restyled each frame.
- `setState` in `requestAnimationFrame`, `pointermove`, `scroll`: a render per frame.
- Reading `offsetHeight` or `getBoundingClientRect` after writing styles in the same frame: forced layout.
- Twenty idle loops off screen: pause with `IntersectionObserver` and on `visibilitychange`.

## `will-change`

Last step, after a seen shift or a measured drop. Name the property: `transform`, `scale`, `opacity`, `filter`. Never `all`, never on large containers. `transform` and `filter` make a containing block for `position: fixed` children, so a modal inside can move; `opacity` only makes a new stacking context.

## Motion in parts

With `LazyMotion` use `m` from `motion/react-m`. `domAnimation` has animations, exits, hover, tap, focus; drag and layout need `domMax` and silently do nothing without it. Do not add it to a project that imports `motion` directly.

## How to diagnose

In order of how often each is the cause:

1. Which properties animate? Expand `all` and shorthands.
2. Is the page busy at that moment?
3. Does React render on every frame?
4. Does it get worse as content grows?
5. Library version, large blur, number of elements at once.
6. Only then layers.

Confirm with the DevTools Performance panel (dropped frames, long tasks) and a phone over remote debugging. CPU throttling models a slow processor, not a weak graphics chip.

## Report

Element and `file:line`, cause, before, after, "read from code" or "measured on". Most expensive first.
