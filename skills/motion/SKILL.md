---
name: motion
description: Motion of every kind, built, fixed, reviewed or removed. Animation, transition, easing, spring, duration, stagger, hover and press feedback, enter and exit, dropdown, modal, toast, drawer, sheet, drag, swipe, gesture, icon swap, layout animation, page transition, scroll reveal, React Native and Expo motion, haptics, dropped frames, jank, interruptible motion, reduced motion; and the physics and character of moving objects - weight, mass, gravity, inertia, bounce, squash and stretch, material, emotion, Disney principles for illustrations, logos, mascots, Lottie and film shots. Use when asked to animate something, make it feel alive, smoother, heavier, lighter or more realistic, to tone motion down, or to check motion in finished work. Not for GSAP code in a project that already uses GSAP (skill gsap), not for producing a whole video (motion-studio, hyperframes) and not for static visual detail.
---

# Motion

One skill for all motion. This file holds the decisions every task needs. Details live in one section file each, one level down.

## 1. Which world is it

Decide first, because the rules differ and sometimes reverse.

| World | What moves | What wins |
| --- | --- | --- |
| **Interface** | Buttons, menus, panels, lists, pages, app screens | Speed and clarity. The person is waiting |
| **Object or character** | Illustration, mascot, logo, product, 3D prop, film shot | Believable weight and intent. The person is watching |

An illustration inside an interface follows the object rules for its own drawing and the interface rules for when it plays and whether it blocks anything.

## 2. Open the section

Read the whole section that matches before writing code. Open a second one only when the task crosses into it. After a long session is compacted, open the section again instead of working from memory.

| Task | Section |
| --- | --- |
| Button, tooltip, dropdown, modal, toast, accordion, tabs, hold to confirm, scroll reveal | [references/component-recipes.md](references/component-recipes.md) |
| Icon swap, animated height, shared element, theme switch, staged entrance, entry from `display: none`, reduced-motion code | [references/state-recipes.md](references/state-recipes.md) |
| Two or more things move on one event | [references/groups.md](references/groups.md) |
| Drag, swipe, fling, sheet, drawer under a finger, snap points, springs with velocity | [references/gestures.md](references/gestures.md) |
| Weight, falling, bouncing, material, squash, character, emotion, idle life | [references/physics.md](references/physics.md) |
| React Native or Expo | [references/mobile-app.md](references/mobile-app.md), code in [references/mobile-app-recipes.md](references/mobile-app-recipes.md) |
| It stutters, lags, drops frames | [references/performance.md](references/performance.md) |
| It jumps, restarts, ignores clicks when used fast | [references/interruption.md](references/interruption.md) |
| Review motion, find where it is missing, plan fixes for another agent | [references/review.md](references/review.md) |
| Remove or tone down motion | [references/removal.md](references/removal.md) |

Real simulation (rigid bodies, fracture, cloth, liquid, smoke) is a solver's job, not hand-set curves: see the end of `physics.md`. Authors and licences: [references/sources.md](references/sources.md).

## 3. Interface motion: the decisions in order

### Should it move at all

| Seen | Decision |
| --- | --- |
| 100+ times a day; a global shortcut, a command palette, arrow keys in a list | No animation. A dialog opened with Enter keeps its normal motion |
| Tens of times a day (hover, rows, tab content, a context menu) | Nothing, or color and opacity in 150ms or less. A menu may animate only its closing. A tab indicator may travel |
| Occasionally (modal, drawer, toast) | Standard motion |
| Rarely or once (first run, success, empty state) | Room for delight |

Name the purpose in one word: feedback, spatial consistency, state, bridging a jarring change, explanation, delight (rare tier only). No word, no animation. Data a person is reading does not move for style.

If the request fails here, say so and offer the still alternative. When the person has clearly decided they want it anyway, build it well.

### Tool: the cheapest that works

CSS transition for states -> `@starting-style` for entry on mount -> CSS keyframes for one-time or endless motion -> WAAPI for control without a library -> Motion for springs, exits, layout and gestures. Do not add a library for a fade. A toast, drawer, menu or dialog starts from the project's component library or a native element (`dialog`, `popover`), never from a bare `div`. A new library is proposed, not slipped in.

### Properties

`transform` and `opacity`. Allowed with a reason: `clip-path`, small `filter: blur()`, measured height for an accordion. Never `transition: all`.

### Values

The project's own tokens win when they are consistent. Otherwise:

```css
--ease-out: cubic-bezier(0.23, 1, 0.32, 1);      /* enter, exit, default */
--ease-in-out: cubic-bezier(0.77, 0, 0.175, 1);  /* moving or morphing on screen */
--ease-drawer: cubic-bezier(0.32, 0.72, 0, 1);   /* edge-attached sheet */
/* ease for hover and color, linear for progress, loops and holds */
```

| Element | Enter | Start state |
| --- | --- | --- |
| Press | 100-160ms | to `scale(0.97)`, never on a disabled control |
| Tooltip | 125-150ms | `scale(0.97)` + opacity |
| Dropdown, select, popover | 150-250ms | `scale(0.96)` + opacity |
| Modal, panel | 200-350ms | `scale(0.98)` + opacity: the larger the surface, the smaller the change |
| Drawer, sheet | 350-500ms | its own size, on `--ease-drawer` |
| Toast | 400ms `ease` | its own height, from the edge it lives on |

- Everything else in an interface stays under 300ms.
- **Exit** is shorter (about 60-75% of the enter) and smaller, along the path it came by.
- A popup grows from its trigger (`transform-origin`: Base UI `var(--transform-origin)`, Radix `var(--radix-<part>-content-transform-origin)`). A centered dialog keeps its center.
- Travel only far enough to show direction: 4px text swap, 8px page, 8-16px small elements.
- **Spring** when a finger or a physical object is involved. Without a throw: `{ type: "spring", duration: 0.3-0.45, bounce: 0 }`. After a throw the release speed must be kept, and that form loses it: see `gestures.md`. Bounce 0.1-0.2 only when the person threw the thing.

### Always ships with it

- Interruptible: transitions or springs for anything that can be triggered again, never keyframes. State changes on the click, not when the animation ends.
- `prefers-reduced-motion`: drop travel, large scale, blur, throws and rubber effects; keep a short opacity change and the small press response.
- Hover motion inside `@media (hover: hover)`.
- The visible state is the default state: content must not stay hidden if the animation never runs.
- Nothing on screen waits for an animation to become clickable.
- The state is also shown by color, icon or text, not by motion alone.

## 4. Object and character motion: the decisions in order

1. **Intent.** What should the viewer feel, and what is the small story: setup, action, settle.
2. **Mass and material.** Heavy or light, rigid or soft. Weight shows in the wind-up, the impact, the settle and what the surroundings do, not in a slower fall: gravity pulls everything at the same rate.
3. **Curves.** A falling thing accelerates (this is where ease-in belongs), a thrown thing slows as it rises, a push starts sharply and friction ends it.
4. **Arcs.** Living things and thrown things travel on curves. Machines may go straight.
5. **Overlap.** Parts arrive at different times: the loose follows the solid.
6. **Hold.** Leave stillness after the action, or nothing reads.

Exact numbers, keyframes and the weight table are in `physics.md`. Read it for any task of this kind.

## 5. Where the sources disagree, settled

| Question | Our rule |
| --- | --- |
| Press scale 0.96 or 0.97 | 0.97, unless the project already uses one value everywhere |
| `ease-in` on exit | Interface: no, ease-out and shorter. Object or character leaving the frame, or falling: yes |
| Linear easing | Only progress, loops, holds and constant speed |
| Always three layers of motion | Illustration and film only. In an interface one thing moves |
| Never opacity alone | Rare moments may add movement. Frequent changes and reduced motion use opacity alone |
| Even stagger | Even steps up to 4 items, shrinking steps beyond that. 30-80ms in a product, 80-150ms once on a marketing page |
| Anticipation before the action | Characters and objects. Never before the response to a click |
| Bounce | Interface 0, after a throw 0.1-0.2, a playful character as the material allows |

## 6. Finish

Before saying it is done:

1. Trigger it, reverse it halfway, trigger it five times fast.
2. Play it at a tenth of the speed. Content fades with its container, the origin is right, nothing jumps on the first or last frame.
3. Turn on reduced motion.
4. Touch and gestures: a real phone. Name it as not checked if there was none.

Report in a few lines: what moves and why, what was left still on purpose, what still needs an eye or a device. The code is the deliverable.
