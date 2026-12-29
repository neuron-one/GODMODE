# Remove or tone down motion

Only subtract: delete, reduce, clean up. An animation that should stay but is badly made is listed, not rebuilt.

## The test

```
A global shortcut, a command palette, arrow keys in a list? -> delete
Seen 100+ times a day?                                  -> delete
On data being read (charts, tables, numbers)?           -> delete, unless it shows a real change of value
No purpose you can name?                                -> delete, unless a rare first-time moment
Purpose, but tens of times a day?                       -> reduce
Over budget, or a slide where a fade says the same?     -> reduce
Otherwise                                               -> keep
```

Deleting everything is also a mistake: a toast that teleports is worse than one that slides. Marketing pages get more room, but one entrance at the top, not a reveal on every section.

| Now | Reduced to |
| --- | --- |
| Hover scale, lift, growing shadow | Color or opacity, up to 150ms |
| Slide or scale on a frequent surface | Opacity, 150ms |
| Over 300ms, not a panel or toast | 200-250ms, same curve |
| Stagger over 80ms, or over 300ms in total | Up to 30ms, or the group as one |
| Endless loop | Once, or still |

Usual suspects: animated command palette, sliding tabs, page transitions inside an app, hover on rows, `whileInView` on every section, pulsing badges, glowing borders, charts redrawn on each load, numbers counting up on load, spinners and skeletons under 300ms.

## Before deleting, check what depends on it

- **Hidden start state.** `opacity: 0` in a class, keyframe or `initial` that only the animation removes. Take it out together, or the element stays invisible.
- **Code that waits.** `onAnimationEnd`, `transitionend`, `onExitComplete`, `setTimeout` as long as the animation: cleanup, navigation, focus. Move that work to the moment of closing.
- **Delayed unmount.** `AnimatePresence` held the component during its exit. Now it leaves at once: anything that read its last state or position breaks.
- **A masked jump.** `layout` or FLIP may hide a layout shift. If the jump appears, keep the animation and report the shift.
- **Focus.** Focus moved in a callback now moves immediately.
- **Tests** that wait for classes or durations.
- **Remaining props.** A `motion.div` may still need `layout`, `drag` or `whileTap`.

## Clean up

Unused `@keyframes`, utilities, variants, tokens, empty `AnimatePresence`, `motion.div` with no motion props back to `div`, unused imports. Removing the library from the project is proposed, not done.

## Finish

Type check and tests, then search for every removed name. Report: what was removed or reduced and which line of the test decided it, what was kept and why, what is badly made but stays, which of the dependencies above applied.
