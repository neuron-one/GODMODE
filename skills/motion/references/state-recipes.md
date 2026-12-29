# State recipes (web)

Values here are for rare moments: a first load, a success, a play button. Frequent changes follow SKILL.md section 3.

## Contents

- Reduced-motion fallback
- Enter animations
- Exit animations
- Menus opened all day
- Icon swap
- Shared layout animation
- Presence modes
- Animated height
- Suppress transitions on theme switch
- One transition for the surface
- Changing pages, following the scroll, loading

## Reduced-motion fallback

The opacity fade runs for everyone, and movement, scale and blur join it only without the preference:

```css
.panel {
  transition: opacity 150ms ease-out;
}

@media (prefers-reduced-motion: no-preference) {
  .panel {
    transition-property: opacity, translate, scale, filter;
    transition-duration: 300ms;
  }
}
```

In Tailwind, prefix movement, scale and blur utilities with `motion-safe:`:

```tsx
<div
  className={cn(
    "transition-opacity duration-150 ease-out",
    "motion-safe:transition-[opacity,translate,scale,filter] motion-safe:duration-300",
    open
      ? "opacity-100 motion-safe:translate-y-0 motion-safe:blur-[0px]"
      : "opacity-0 motion-safe:translate-y-3 motion-safe:blur-[4px]",
  )}
/>
```

In Motion, wrap the app in `<MotionConfig reducedMotion="user">`. It turns off transform and layout animations under the preference and keeps opacity. Blur still runs there, so branch on `useReducedMotion()` where a recipe animates `filter`:

```tsx
<MotionConfig reducedMotion="user">{children}</MotionConfig>

function Panel() {
  const reduce = useReducedMotion();
  return (
    <motion.div
      animate={{ opacity: 1, y: 0, filter: "blur(0px)" }}
      initial={reduce ? { opacity: 0 } : { opacity: 0, y: 12, filter: "blur(4px)" }}
      transition={{ duration: 0.3, ease: "easeOut" }}
    />
  );
}
```

## Enter animations

Split a short display headline into words, staggered `80ms` apart, where it should read word by word.

### Motion

```tsx
const item = {
  hidden: { opacity: 0, y: 12, filter: "blur(4px)" },
  visible: {
    opacity: 1,
    y: 0,
    filter: "blur(0px)",
    transition: { duration: 0.3, ease: "easeOut" },
  },
};

function PageHeader() {
  return (
    <motion.div
      initial="hidden"
      animate="visible"
      variants={{ visible: { transition: { staggerChildren: 0.06 } } }}
    >
      <motion.h1 variants={item}>Welcome</motion.h1>
      <motion.p variants={item}>A description of the page.</motion.p>
      <motion.div variants={item}>
        <Button>Get started</Button>
      </motion.div>
    </motion.div>
  );
}
```

Where the installed Motion version marks `staggerChildren` as deprecated, use `delayChildren: stagger(0.06)` instead.

### CSS

The hidden state lives in the `from` keyframe, so an item whose animation never runs stays visible. Reduced motion keeps only the opacity keyframe.

```css
.stagger-item {
  animation: fade-in 300ms ease-out both;
}

@media (prefers-reduced-motion: no-preference) {
  .stagger-item {
    animation-name: fade-in-up;
  }
}

.stagger-item:nth-child(2) { animation-delay: 100ms; }
.stagger-item:nth-child(3) { animation-delay: 200ms; }

@keyframes fade-in {
  from { opacity: 0; }
}

@keyframes fade-in-up {
  from {
    opacity: 0;
    transform: translateY(12px);
    filter: blur(4px);
  }
}
```

### Entering from display: none

A popover, dialog or element toggled from `display: none` has no previous style to transition from. `@starting-style` supplies one, and `transition-behavior: allow-discrete` keeps it rendered through the exit. The open state's duration applies on enter and the closed state's on exit.

```css
[popover] {
  opacity: 0;
  transition-property: opacity, display, overlay;
  transition-duration: 150ms;
  transition-timing-function: ease-out;
  transition-behavior: allow-discrete;
}

[popover]:popover-open {
  opacity: 1;
  transition-duration: 250ms;
}

@starting-style {
  [popover]:popover-open {
    opacity: 0;
  }
}

@media (prefers-reduced-motion: no-preference) {
  [popover] {
    translate: 0 12px;
    transition-property: opacity, translate, display, overlay;
  }

  [popover]:popover-open {
    translate: 0 0;
  }

  @starting-style {
    [popover]:popover-open {
      translate: 0 12px;
    }
  }
}
```

`@starting-style` and discrete `display` transitions are Baseline 2024. Without `overlay` support the entry still animates and only the exit is instant.

## Exit animations

```tsx
<motion.div exit={{ opacity: 0, y: -12, filter: "blur(4px)", transition: { duration: 0.15, ease: "easeOut" } }} />
```

Off the screen only when the thing came from there: `x: "-100%"` over 200ms. When motion adds no information, remove at once.

## Menus opened all day

With Base UI, style the ending state and leave the starting state alone:

```css
.popup {
  transition: opacity 150ms ease-out, scale 150ms ease-out;
}

.popup[data-ending-style] {
  opacity: 0;
  scale: 0.99;
}
```

## Icon swap

The button needs an accessible name (`aria-label` that says the action), and both icons are `aria-hidden`. Use the library the component already imports (`motion/react` or `framer-motion`). None: the CSS form below.

```tsx
import { AnimatePresence, motion, useReducedMotion } from "motion/react";

function IconButton({ isActive, icon: Icon }) {
  const reduce = useReducedMotion();
  const hidden = reduce ? { opacity: 0 } : { opacity: 0, scale: 0.25, filter: "blur(4px)" };
  const shown = reduce ? { opacity: 1 } : { opacity: 1, scale: 1, filter: "blur(0px)" };
  return (
    <button className="relative">
      <AnimatePresence initial={false} mode="popLayout">
        <motion.span
          className="inline-flex"
          key={isActive ? "active" : "inactive"}
          initial={hidden}
          animate={shown}
          exit={hidden}
          transition={{ type: "spring", duration: 0.3, bounce: 0 }}
        >
          <Icon />
        </motion.span>
      </AnimatePresence>
    </button>
  );
}
```

The wrapper is `inline-flex` because a transform does nothing on an inline box. `initial={false}` keeps the default icon from animating in on mount. `useReducedMotion()` drops scale and blur under the preference, so only the opacity cross-fade runs.

### CSS, both icons in the DOM

Both icons stay mounted in one grid cell, so enter and exit both animate and the larger icon sets the size. The `motion-reduce:` classes leave only the opacity fade under reduced motion.

```tsx
const layer = cn(
  "[grid-area:1/1] transition-[opacity,filter,scale] duration-300",
  "ease-[cubic-bezier(0.2,0,0,1)]",
  "motion-reduce:scale-100 motion-reduce:blur-[0px]"
);
const shown = "scale-100 opacity-100 blur-[0px]";
const hidden = "scale-[0.25] opacity-0 blur-[4px]";

function IconButton({ isActive, ActiveIcon, InactiveIcon }) {
  return (
    <button>
      <span className="grid place-items-center">
        <span className={cn(layer, isActive ? shown : hidden)}>
          <ActiveIcon />
        </span>
        <span className={cn(layer, isActive ? hidden : shown)}>
          <InactiveIcon />
        </span>
      </span>
    </button>
  );
}
```

In Tailwind 4 `scale-*` and `translate-*` write the `scale` and `translate` properties, so `transition-[...scale]` animates them. In Tailwind 3 they write `transform`: use `transition-[opacity,transform,filter]`.

## Shared layout animation

Each state renders its own element, and the elements share a `layoutId`. Motion measures both and animates from one to the other, so nothing is moved by hand.

```tsx
function Card({ expanded }) {
  return expanded ? (
    <motion.div className="absolute inset-4" layoutId="card" />
  ) : (
    <motion.div className="size-16" layoutId="card" />
  );
}
```

Several elements can move at once when each pair has its own id, as in `circle-1`, `circle-2` and `circle-3`. Build ids in a list from the item's key.

### Values that differ between states

Position and size come from each state's classes. A value Motion has to interpolate through the move, such as the radius, goes through `animate`:

```tsx
<motion.div
  animate={{ borderRadius: expanded ? "8px" : "32px" }}
  className={cn("absolute bg-surface", expanded ? "inset-4" : "size-8")}
  layoutId="card"
/>
```

### With AnimatePresence

Content that fades while the shared element moves sits inside `AnimatePresence`. A shared element that swaps one state for the other sits outside it:

```tsx
<AnimatedCircle layoutId="circle-1" />

<AnimatePresence>
  {showArrows && (
    <motion.div
      animate={{ opacity: 1, filter: "blur(0px)" }}
      exit={{ opacity: 0, filter: "blur(4px)" }}
      initial={{ opacity: 0, filter: "blur(4px)" }}
      key="arrows"
    />
  )}
</AnimatePresence>

<AnimatedCircle layoutId="circle-2" />
```

### Tab indicator

This shows the indicator only. Put it inside the project's tabs primitive, which brings arrow keys, roving focus and panel links. Render the indicator only inside the active tab and let the shared id carry it across. The label sits above it:

```tsx
<div role="tablist">
  {tabs.map((tab) => (
    <button
      aria-selected={active === tab}
      className="relative"
      key={tab}
      onClick={() => setActive(tab)}
      role="tab"
      type="button"
    >
      {active === tab && (
        <motion.div
          className="absolute inset-0 rounded-xl bg-surface-active"
          layoutId="tab-indicator"
          transition={{ type: "spring", duration: 0.4, bounce: 0 }}
        />
      )}
      <span className="relative z-10">{tab}</span>
    </button>
  ))}
</div>
```

### Card to dialog

The card and the dialog popup are separate components that share a `layoutId`, and the card stays mounted behind the dialog. `AnimatePresence` keeps the popup in the DOM on close until it has animated back to the card:

```tsx
<motion.button layoutId={`card-${id}`} onClick={() => setOpen(true)} />

<AnimatePresence>
  {open && <motion.div layoutId={`card-${id}`} />}
</AnimatePresence>
```

Keep the project's dialog primitive for focus and dismissal, and render the popup as a `motion` element.

## Presence modes

In `sync` both children take up space while they overlap, which is why two children in the same place need `popLayout`.

A cross-fade between steps of one dialog uses `popLayout`, opacity and a small scale:

```tsx
<AnimatePresence initial={false} mode="popLayout">
  <motion.div
    animate={{ opacity: 1, scale: 1 }}
    exit={{ opacity: 0, scale: 0.98 }}
    initial={{ opacity: 0, scale: 0.98 }}
    key={step}
  >
    <StepContent step={step} />
  </motion.div>
</AnimatePresence>
```

`popLayout` positions the exiting child absolutely, so the parent needs a `position` other than `static`. A custom component used as the direct child has to pass its `ref` to the DOM node.

## Animated height

The outer element animates to a measured number and the inner wrapper is what gets measured:

```tsx
const [ref, bounds] = useMeasure({ offsetSize: true });

<motion.div animate={{ height: step === "default" ? 388 : bounds.height }}>
  <div ref={ref}>{content}</div>
</motion.div>
```

`bounds.height` is `0` until the content mounts and is measured. A dialog that opens on a measured height therefore grows from nothing, which is why the first state above takes a fixed number.

Where the project has no measuring hook, this one is enough:

```tsx
import { useEffect, useState } from "react";

export function useMeasure<T extends HTMLElement>({ offsetSize = false } = {}) {
  const [node, setNode] = useState<T | null>(null);
  const [bounds, setBounds] = useState({ width: 0, height: 0 });

  useEffect(() => {
    if (!node) return;

    const update = () => {
      if (offsetSize) {
        setBounds({ width: node.offsetWidth, height: node.offsetHeight });
        return;
      }
      const { width, height } = node.getBoundingClientRect();
      setBounds({ width, height });
    };

    update();
    const observer = new ResizeObserver(update);
    observer.observe(node);
    return () => observer.disconnect();
  }, [node, offsetSize]);

  return [setNode, bounds] as const;
}
```

`offsetSize` reads the layout size. `getBoundingClientRect` reads the painted size, which is wrong while an ancestor is scaling in.

## Suppress transitions on theme switch

Inject a stylesheet that turns off every transition, force a style flush so the new colors commit while it applies, then remove it after the next frame:

```tsx
"use client";

import { useEffect } from "react";

export function DisableThemeTransitions() {
  useEffect(() => {
    const mql = window.matchMedia("(prefers-color-scheme: dark)");

    const handleChange = () => {
      const style = document.createElement("style");
      style.append(
        document.createTextNode(
          "*,*::before,*::after{transition:none !important}"
        )
      );
      document.head.append(style);

      void document.body.offsetHeight; // forces a synchronous style flush

      requestAnimationFrame(() => {
        requestAnimationFrame(() => style.remove());
      });
    };

    mql.addEventListener("change", handleChange);
    return () => mql.removeEventListener("change", handleChange);
  }, []);

  return null;
}
```

The new theme resolves while the override is still in the document, so no transition starts. The nested `requestAnimationFrame` removes the override only after that paint.

That covers the OS-level change. An in-app toggle needs the same steps around its own flip: apply the override, change the theme, flush and remove. `next-themes` ships this as `disableTransitionOnChange`.

## One transition for the surface

`MotionConfig` sets the default transition for every `motion` element inside it. A child overrides it only where it differs, as a tab indicator at `0.4` does:

```tsx
<MotionConfig transition={{ type: "spring", duration: 0.3, bounce: 0 }}>
  <Dialog />
</MotionConfig>
```

## Changing pages, following the scroll, loading

**Changing pages.** `document.startViewTransition(() => update())` in one document, `@view-transition { navigation: auto; }` in both documents of a multi-page site. A pair of shared elements gets the same `view-transition-name`, unique on the page at that moment. 150-250ms; without support the page simply changes.

```css
@media (prefers-reduced-motion: reduce) {
  ::view-transition-group(*), ::view-transition-old(*), ::view-transition-new(*) { animation: none; }
}
```

**Following the scroll.** The position of the page drives the progress, so there is no duration. Only `transform`, `opacity`, `clip-path`. The content must be readable without it.

```css
@supports (animation-timeline: view()) {
  @media (prefers-reduced-motion: no-preference) {
    .figure { animation: rise linear both; animation-timeline: view(); animation-range: entry 0% entry 60%; }
  }
}
@keyframes rise { from { opacity: 0; translate: 0 24px; } }
```

`animation-timeline` stands after the `animation` shorthand, which resets it. In Motion: `useScroll` + `useTransform`.

**Loading.** Show nothing for the first 150-300ms, then keep the indicator at least 300ms, so it does not flash. A skeleton only when the shape of the content is known. The sheen is a pseudo-element that moves with `transform`, not an animated `background-position`; under reduced motion the skeleton stands still.
