# Groups: several things move on one event

Curves and lengths of a single element are in SKILL.md section 3. This file is about order, overlap and stillness.

A bad group is built by adding: every child gets `delay: i * 0.1`, the panel slides in and then its items trickle in, the new view waits politely for the old one. Good groups are built by **cutting moving parts and running the rest in parallel**. Right reads as a wave, wrong reads as a queue.

## Contents

- Hard rules
- Cast the elements
- Relationship of each pair
- Sync to the moment, not to a delay
- Timing follows the size of the change
- Direction and exits
- Attention loops
- Tool
- Recipe: overlap: CSS stagger with a delay variable
- Recipe: overlap: Motion variants with a non-uniform stagger
- Recipe: together: remove the exiting element from the flow
- Recipe: together: crossfade views in a resizing container
- Recipe: direction-aware steps
- Recipe: sequence: one draw after another
- Recipe: sequence: morph between two rich states with a crossfade
- Recipe: carry: steer a shared layout animation through its parent
- Recipe: imperative orchestration (`useAnimate`)
- Interruption and reduced motion
- Before coding, write the timeline

## Hard rules

1. **One entrance per container.** If the panel slides in, its content is already there.
2. **No stagger on frequent or keyboard-triggered surfaces**: menu rows, palettes, tab content, daily lists.
3. **Shrinking steps for more than 4 items.** Up to 4, even steps are fine.
4. **Nothing waits for the choreography.** Everything visible is clickable.
5. **It survives interruption** (last section).

## Cast the elements

List everything that moves on the event, then give each a role before writing any timing.

| Role | What | Treatment |
| --- | --- | --- |
| **Lead** | The one thing to notice | Moves first, travels most |
| **Support** | Subtitle, buttons, the rest | Follows, shorter and smaller |
| **Decoration** | Badges, accents, dividers | Fades in place, or nothing |
| **Static** | Everything else, including the container whose content animates | Still |

Two leads mean a hierarchy problem that motion cannot solve: say so. Most groups shrink here. A side panel with eight items is one move.

## Relationship of each pair

```
Same object or same moment?                      -> TOGETHER
Order carries no meaning?                        -> TOGETHER (order without meaning is delay)
Would both at once look broken?       no         -> OVERLAP (stagger)
                                      yes        -> SEQUENCE, the second starts just before the first ends
Cannot control the child (layoutId)?             -> CARRY: move its parent
```

**Together**

- A leaving element gives up its space at once, so siblings close the gap while it fades: `AnimatePresence mode="popLayout"`, or `position: absolute` at its current place.
- Swapping views in one box is a crossfade: the old leaves while the new enters. Also `popLayout`; `sync` stacks both.
- Parts of one component share length and curve family. A drawer that opens in 500ms and resizes in 200ms looks like two objects. Set it once with `MotionConfig` or a CSS variable.

**Overlap**

- Product: 30-80ms steps, whole group done within 300ms of delay. In long lists only the first five differ, the rest arrive with the fifth.
- Marketing hero, once per visit: 80-150ms steps on 500-600ms entrances.
- Order by importance, not DOM order. Title and first paragraph can be one beat.
- Vary distance as well as delay: lead 12px, support 6-8px, decoration 0.
- Direction follows reading, or goes outward from the point the person touched.

**Sequence** only when overlap looks wrong: two dense views in a box that changes width and height (`mode="wait"`), one thing passing through another, a drawing with cause and effect (the square, then the tick).

## Sync to the moment, not to a delay

- A secondary effect hooks onto the start, the impact or the settle of the lead. Pulse on the click, not on the hover before it.
- Accents land with the lead: sparks and lines fire in the last 20% of its move (`times: [0.7, 0.9]`), the main one first, the others 40ms behind.
- A repeated action skips the build-up: same proportions, earlier in the timeline.

## Timing follows the size of the change

- Container resize: `clamp(0.15s, delta / 500, 0.27s)`. A tiny change with a full fade is a flicker, a large one with a short fade is a jump.
- Few states: hand-tune each pair. A formula is for too many states to tune.
- In playful motion smaller things may bounce more than large ones.

## Direction and exits

- Forward: new content enters from the right. Back: from the left. Same direction for both contradicts the action. Mirror it in right-to-left languages.
- Pass the direction through `custom` on `AnimatePresence` **and** the child, or the leaving one uses the old direction.
- A group leaves all at once, with no reverse stagger, along the path it came by.

## Attention loops

A hand that taps or an icon that wiggles waits about 2.5s, repeats rarely (6s apart), stops while the person interacts, resumes only after the reset is done, and never runs under reduced motion.

## Tool

- CSS `--delay` per item with `animation-fill-mode: both`: one-time entrances.
- Motion variants with `delayChildren: stagger(...)`: groups tied to React state.
- `useAnimate`: only when several elements answer several events and completion must be awaited.

## Recipe: overlap: CSS stagger with a delay variable

For one-shot entrances (a hero, a personal site intro). Each element carries its own delay in a custom property, so you don't need one class per item. The gaps shrink as the group goes on (120ms, then 80ms), so it reads as a wave, not a metronome.

```tsx
<div className="stagger">
  <h1 style={{ "--delay": "0ms" }}>Title</h1>
  <p style={{ "--delay": "0ms" }}>First paragraph, same beat as the title</p>
  <p style={{ "--delay": "120ms" }}>Supporting paragraph</p>
  <div style={{ "--delay": "200ms" }}>CTAs</div>
</div>
```

```css
.stagger > * {
  animation: enter 0.6s ease both;
  animation-delay: var(--delay, 0ms);
}

@keyframes enter {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
}

@media (prefers-reduced-motion: reduce) {
  .stagger > * {
    animation-name: fade;
    animation-delay: 0ms;
  }
  @keyframes fade {
    from { opacity: 0; }
  }
}
```

- `both` is required. `backwards` applies the first keyframe during the delay, so later items don't flash their final state before they animate. `forwards` keeps the end state.
- Omitting `to` makes the keyframe animate to the element's own styles.
- Changing a custom property on a parent recalculates styles for every descendant. That's fine for a one-shot entrance, but don't drive per-frame values (a drag) through an inherited variable on a large tree.

## Recipe: overlap: Motion variants with a non-uniform stagger

```tsx
import { motion, stagger } from "motion/react";

const list = {
  hidden: {},
  show: {
    transition: {
      // Delays shrink as the group goes on, so it reads as a wave, not a metronome
      delayChildren: stagger(0.06, { ease: "easeOut" }),
    },
  },
};

const lead = {
  hidden: { opacity: 0, y: 12 },
  show: { opacity: 1, y: 0, transition: { duration: 0.5, ease: [0.23, 1, 0.32, 1] } },
};

const support = {
  hidden: { opacity: 0, y: 6 },
  show: { opacity: 1, y: 0, transition: { duration: 0.4, ease: [0.23, 1, 0.32, 1] } },
};

const decoration = {
  hidden: { opacity: 0 },
  show: { opacity: 1, transition: { duration: 0.3 } },
};

<motion.section variants={list} initial="hidden" animate="show">
  <motion.span variants={decoration}>New</motion.span>
  <motion.h1 variants={lead}>Title</motion.h1>
  <motion.p variants={support}>Subtitle</motion.p>
  <motion.div variants={support}>CTAs</motion.div>
</motion.section>
```

- Each role gets its own variant (distance, duration). The stagger only sets *when* each one starts.
- `stagger(0.05, { from: "center" })` radiates out from the middle. Use a number index to radiate from the item the user interacted with.
- Older Motion versions use `staggerChildren: 0.06` instead of `delayChildren: stagger(...)`.
- For long lists, give items beyond the first 5 the same delay as the 5th, so the group never takes longer than ~300ms.

## Recipe: together: remove the exiting element from the flow

Siblings close the gap *while* the removed item fades, not after.

```tsx
<ul>
  <AnimatePresence mode="popLayout" initial={false}>
    {chips.map((chip) => (
      <motion.li
        key={chip.id}
        layout
        exit={{ opacity: 0, scale: 0.95 }}
        transition={{ duration: 0.2, ease: [0.23, 1, 0.32, 1] }}
      >
        {chip.label}
      </motion.li>
    ))}
  </AnimatePresence>
</ul>
```

Without a library: before running the exit, read the element's offset, set `position: absolute` with that `top`/`left` on it (the parent needs `position: relative`), then animate it out. Animate the siblings with FLIP or let them reflow.

## Recipe: together: crossfade views in a resizing container

The container's height and the content swap are one object: same duration, same easing family.

```tsx
const ref = useRef<HTMLDivElement>(null);
const [size, setSize] = useState<{ height: number | "auto"; fade: number }>({ height: "auto", fade: 0.15 });

useLayoutEffect(() => {
  if (!ref.current) return;
  const watch = new ResizeObserver(([entry]) => {
    const height = entry.contentRect.height;
    // The fade lasts longer the further the container moves
    setSize((old) => ({
      height,
      fade: old.height === "auto" ? 0.15 : Math.min(Math.max(Math.abs(height - old.height) / 500, 0.15), 0.27),
    }));
  });
  watch.observe(ref.current);
  return () => watch.disconnect();
}, []);

<motion.div
  animate={{ height: size.height }}
  transition={{ duration: 0.27, ease: [0.25, 1, 0.5, 1] }}
  style={{ overflow: "hidden" }}
>
  <div ref={ref} style={{ position: "relative" }}>
    <AnimatePresence initial={false} mode="popLayout">
      <motion.div
        key={view}
        initial={{ opacity: 0, scale: 0.96 }}
        animate={{ opacity: 1, scale: 1 }}
        exit={{ opacity: 0, scale: 0.96 }}
        transition={{ duration: size.fade, ease: "easeOut" }}
      >
        {content}
      </motion.div>
    </AnimatePresence>
  </div>
</motion.div>
```

- The height uses a strong `ease-out`, and the content uses a lighter curve from the same family, so the swap stays visible without falling out of sync.
- `key` on the child is what tells `AnimatePresence` a view left. A missing key is the first thing to check when an exit doesn't play.
- If the container is part of a larger component (a drawer), bring that component's own open duration in line with this one so the whole thing feels like one entity.

## Recipe: direction-aware steps

```tsx
const [[step, direction], setStep] = useState([0, 0]);
const go = (d: 1 | -1) => setStep(([s]) => [s + d, d]);

const variants = {
  initial: (d: number) => ({ x: `${110 * d}%`, opacity: 0 }),
  active: { x: "0%", opacity: 1 },
  exit: (d: number) => ({ x: `${-110 * d}%`, opacity: 0 }),
};

<MotionConfig transition={{ type: "spring", duration: 0.5, bounce: 0 }}>
  <AnimatePresence mode="popLayout" initial={false} custom={direction}>
    <motion.div
      key={step}
      custom={direction}
      variants={variants}
      initial="initial"
      animate="active"
      exit="exit"
    >
      {content}
    </motion.div>
  </AnimatePresence>
  <motion.div layout>{/* Back / Continue follow the height change */}</motion.div>
</MotionConfig>
```

`custom` goes on **both** `AnimatePresence` and the child. The exiting child reads the latest direction from `AnimatePresence`. Without that, it uses the direction it had when it mounted.

For small containers or similar views, swap the 110% slide for a crossfade with an 8px shift and a light blur. The eyes barely move and the change still reads.

## Recipe: sequence: one draw after another

```css
.square {
  animation: draw 0.6s cubic-bezier(0.645, 0.045, 0.355, 1) forwards;
}

.checkmark {
  animation: draw 0.4s cubic-bezier(0.645, 0.045, 0.355, 1) forwards;
  animation-delay: 0.5s; /* just before the square's 0.6s ends */
}

@keyframes draw {
  to { stroke-dashoffset: 0; }
}
```

With `pathLength="100"` on both paths, `stroke-dasharray: 100; stroke-dashoffset: 100` hides each one with round numbers. Starting the checkmark 0.1s before the square finishes makes the handoff read as one gesture.

## Recipe: sequence: morph between two rich states with a crossfade

`mode="wait"` is the safe default when a container changes width *and* height between dense views. To keep a crossfade anyway:

Only for views with nothing to press or fill in, or with a still copy (a picture of the view, `inert`, `aria-hidden`, no ids, no effects). Two live copies of a form mean double focus stops and double submits.

1. Render the active view twice. Copy A animates only the **enter**. Copy B is `position: absolute`, sits at `opacity: 0`, and only becomes visible while **exiting**: its exit is a keyframe that starts at `opacity: 1` and fades out.
2. Give the exiting copy its own transform depending on where the container is going. Scale it up if the next state is larger and down if it's smaller, with `scaleX` pulling it toward the center when the container narrows so it doesn't bleed out of the edges.
3. With a handful of states, hardcode these values (and the spring bounce) per state pair, and pass them through `custom`. Smaller states get more bounce.

## Recipe: carry: steer a shared layout animation through its parent

You can't customize the path a `layoutId` animation takes, but you can move the container it lands in.

```tsx
<motion.div
  animate={{ y: 73 }}
  transition={{ delay: 0.13, duration: 0.3, ease: [0.23, 1, 0.32, 1] }}
>
  {selected.map((img) => (
    <motion.img key={img.id} layoutId={img.id} src={img.src} />
  ))}
</motion.div>
```

The images morph into the bin *and* drop with it. Show the bin's front face with a delay timed to when the images have almost landed, so they never visibly pass through it.

## Recipe: imperative orchestration (`useAnimate`)

Use this only when several elements coordinate across several events and you need to await completion.

```tsx
const [scope, animate] = useAnimate();
const running = useRef<ReturnType<typeof animate>[]>([]);

function play(steps: ReturnType<typeof animate>[]) {
  running.current.forEach((a) => a.stop()); // never stack sequences
  running.current = steps;
  return Promise.all(steps);
}

const onEnter = async () => {
  await play([
    animate("[data-animate='icon']", { y: -4 }, { duration: 0.3 }),
    ...[...scope.current.querySelectorAll("[data-animate='line']")].map((el, i) =>
      animate(
        el,
        { strokeDashoffset: [1.05, 0] },
        { duration: 0.5, times: [0.7, 0.9], delay: i === 1 ? 0 : 0.04 },
      ),
    ),
  ]);
};

const onClick = () => {
  // A repeat action skips the buildup: the same proportions, earlier in the timeline
  play([animate("[data-animate='bg']", { scale: [1, 0.96, 1.02, 1] }, { duration: 0.4 })]);
};

const onLeave = async () => {
  await play([/* reset every element */]);
  startIdle(); // only once the reset has finished
};

function startIdle() {
  // Tracked in `running`, so the next onEnter stops the loop
  running.current = [
    animate("[data-animate='icon']", { y: [0, -3, 0] }, {
      delay: 2.5,
      repeat: Infinity,
      repeatDelay: 6,
    }),
  ];
}
```

- Target elements with `data-animate` selectors inside `scope` instead of keeping a ref per element.
- Await `Promise.all` when the durations differ. Awaiting just one animation is only safe when they all share a duration.

## Interruption and reduced motion

- Leave halfway, click Next twice fast, switch menus while the first opens. Every run stops what is in flight before it starts.
- An idle loop resumes after `await Promise.all(...)` of all resets, or it fights them.
- Fast view switching can leave two children mounted: stable unique `key`, check the DOM.
- Reduced motion: no delays, no movement, the group fades in together. If the sequence is the explanation, jump between its steps.

## Before coding, write the timeline

| Element | Role | Starts | Length | Motion | Relation |
| --- | --- | --- | --- | --- | --- |
| Title | Lead | 0ms | 500ms | fade + 12px | - |
| Subtitle | Support | 80ms | 400ms | fade + 8px | overlaps title |
| Buttons | Support | 140ms | 400ms | fade + 6px | overlaps subtitle |
| Badge | Decoration | 0ms | 300ms | fade | with title |

Then record the result and step through it. If you would skip it on the 50th use of the day, cut it.
