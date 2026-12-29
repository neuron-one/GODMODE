# Interruption: every animation can be turned around halfway

People close a menu while it is still opening. A test that clicks once and waits never sees the fault.

## Rules

1. Animate from where the element is now, never from where the last animation would have ended.
2. Never make the person wait: no disabled trigger, no ignored click, no queue.
3. State changes on the click. The animation shows the state, it does not decide it.
4. Do not fix it by removing the animation, unless it should not exist (`removal.md`).

## Find

Everything that opens, closes, moves or switches. Search: `@keyframes`, `animation:`, `animate-`, `transition`, `AnimatePresence`, `animate(`, `onAnimationEnd`, `onTransitionEnd`, `onExitComplete`, `setTimeout`, `isAnimating`.

## Break

Slowed down to see it, then at full speed. In a script: interrupt at 30% and 70%, record computed `transform` and `opacity` each frame. A jump is one frame that changes far more than its neighbours.

- Close while opening, open while closing.
- Toggle five times in a second: it ends in the state of the last click.
- Third tab before the second has settled.
- Escape halfway: it closes, focus returns to the trigger.
- Click the page behind while it closes: the click goes through.
- Grab a moving drawer, let go: it keeps its speed.

Only on demo data in a local or test environment.

## Fix the cause

| Seen | Cause | Fix |
| --- | --- | --- |
| Jumps to fully open, then closes | Keyframes start from their first frame | Transition between two states, `@starting-style` for entry |
| Starts from zero on each click | Changing `key`, or `initial` applied again | Keep it mounted, change its state |
| Clicks ignored until done | `isAnimating` guard, disabled trigger | Delete the guard |
| New content waits for the old | `AnimatePresence mode="wait"` | `popLayout` or `sync` |
| Page blocked after closing | Overlay still catches clicks | `pointer-events: none` when closing starts |
| Vanishes or stays after fast toggles | An old timeout or `animationend` | Cancel on every change, check the current state before unmounting |
| Drawer stops dead on grab or release | Fixed duration from zero speed | Spring from current position and speed |

`mode="wait"` is still right between two dense views in a box that changes both width and height.

Keyframes are fine for what never reverses: spinners, marquees, a one-time entrance.

## Report

| Where | Interrupted by | What happened | Fix |
| --- | --- | --- | --- |

Then what was tried and held, and what needs a real finger. Say if the code was only read, not run.
