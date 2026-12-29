---
name: ui-details
description: Exact static detail of an interface, built, fixed or reviewed. Typography, type scale, line height, wrapping, truncation; color palettes, OKLCH, tokens, contrast, dark mode; spacing, alignment, grouping, responsive layout, container queries, right-to-left; radius, shadows, borders, image outlines, icons, glass and translucent surfaces; button labels, error messages, empty states, interface text; accessibility, focus, keyboard, ARIA, forms, hit areas, screen readers, WCAG; layout shift, jumping content, skeletons; data tables; which component library to use, toasts with Sonner. Use when a screen feels off or unfinished, when asked to polish, check or review an interface, or for any of these topics alone. Not for inventing the look of a new page (hallmark, impeccable, taste-skill), not for motion (motion) and not for the phone feel of a web app (mobile-native).
---

# Interface details

One skill for everything still in an interface. This file holds the values and rules every screen needs. Each section file goes deep on one subject.

**This skill finishes a look, it does not choose one.** The composition, color, pictures and character come from the design route or the existing screen. Fix what is wrong inside them and keep what gives them character: a defect in a mini chart, a logo or a colored card is repaired, not solved by deleting it.

## 1. Open the section

Read the whole section that matches before writing code. For a small fix the values below are often enough. After a long session is compacted, open the section again.

| Subject | Section |
| --- | --- |
| Fonts, scale, line height, wrapping, numbers, truncation | [references/typography.md](references/typography.md) |
| Building a palette, ramps, dark mode, token names | [references/palette.md](references/palette.md) |
| Measuring contrast, meaning of color, gradients, formats | [references/color-use.md](references/color-use.md) |
| Grouping, alignment, breakpoints, shrinking, right-to-left | [references/layout.md](references/layout.md) |
| Radius, shadows, borders, icons, images, glass | [references/surfaces.md](references/surfaces.md) |
| Labels, errors, empty states, confirmations, plurals | [references/writing.md](references/writing.md) |
| Semantics, focus, keyboard, screen readers, zoom | [references/accessibility.md](references/accessibility.md) |
| Forms, inputs, validation, submit, hit areas | [references/forms-and-targets.md](references/forms-and-targets.md) |
| Content jumps, skeletons, buttons that change width | [references/layout-shift.md](references/layout-shift.md) |
| Data tables: sorting, selection, narrow screens | [references/tables.md](references/tables.md) |
| Which library, toasts | [references/components.md](references/components.md) |
| Review of a screen, upgrade of an existing one | [references/review.md](references/review.md) |

Authors and licences: [references/sources.md](references/sources.md).

## 2. The project comes first

- Its tokens, components, density and voice win over the numbers here. A deliberate, consistent choice is not a defect. The same detail done two ways is.
- Write in its styling system. No new library, font or color format unless asked.
- Change only what the task needs.
- Exception: what stops a person from reading, reaching or understanding is a defect whatever the style guide says.

## 3. Order of work

Foundations before polish. A perfect shadow on a button nobody can reach is worth nothing.

1. Works for everyone: native elements, names, focus, keyboard.
2. Structure: what is grouped, what is first, what happens at 320px.
3. Words.
4. Type.
5. Color.
6. Surfaces and icons.
7. All states: empty, loading, error, one item, too many items, very long text.

## 4. Values used on almost every screen

**Type**

- Body 16px, interface text from 14px, captions 13px, never below 12px. Sizes in `rem`, line height unitless.
- Line height: display 1.1, headings 1.2-1.3, body 1.5-1.6, anything of three or more lines at least 1.4.
- Letter spacing: `-0.01em` to `-0.02em` from 24px up, 0 for body, `0.05em` for small capitals.
- 60-75 characters per line, which is about `45ch` to `60ch`.
- `text-wrap: balance` on headings, `pretty` on paragraphs. `tabular-nums` on numbers that change or stand in columns.
- Below 18px weight 400 or heavier.

**Space**

- The gap between groups is at least twice the gap inside a group.
- Group with space, then with a background, then with a line.
- 12px between bordered controls, 24px between the glyphs of borderless ones.
- `min-width: 0` on the flex child with text, `flex-shrink: 0` on icons and avatars, `minmax(0, 1fr)` on grid tracks.
- `margin-inline`, `padding-inline`, `inset-inline`, `text-align: start` where the layout mirrors.

**Surfaces**

- Outer radius = inner radius + padding (+ border).
- Shadow for elevation, border for structure: dividers, tables, inputs.
- Icon stroke follows the text beside it: weight 400 takes 1.5px, 500-600 takes 2px, 700 takes 2.5px, as drawn at 20-24px. A quarter less at 16px.
- Icon side of a button gets 2px less padding.
- Images: 1px inset outline, black or white at 10%.

**Color**

- One neutral ramp, one accent ramp, only the status ramps the product shows.
- Components use role tokens (`--color-text-secondary`), never raw steps.
- One filled primary action per view.
- Text 4.5:1. Large text (24px, or 18.67px bold), input borders, focus rings and meaningful icons 3:1. Measured on the real background, never estimated.
- Color is never the only carrier of meaning.

**Access**

- `<button>` acts, `<a href>` navigates, `<div onClick>` never.
- Every input has a visible label. Every icon button has a name that says the action.
- A visible `:focus-visible` ring, never `outline: none` without a replacement.
- Targets 44x44px on touch, 24x24px as the hard minimum.
- Inputs at least 16px on phones, or iOS zooms the page.
- Holds at 320px width and 200% zoom.

**Words**

- Buttons start with a verb and name the object: "Delete project", not "OK". "Cancel", "Close", "Next" are clear alone.
- An error says what happened and how to fix it, beside the field.
- Undo beats "Are you sure?" when the action can be reversed.
- A switch is labelled by what is true when it is on.
- One name per thing, one case per element type.

**Stability**

- The final size is known before the content arrives: image dimensions, skeleton of the real height, widest label reserved.
- Only what the person asked for moves.

## 5. Settled for our work

- Text on sites and in products uses ` - ` with spaces instead of long or medium dashes. Ranges take a plain hyphen: 2010-2020. Curly quotes, `…` and non-breaking spaces stay. If a client's house style says otherwise, theirs wins.
- No colored pill badges for status in tables and slides: plain text, with an icon where a second cue is needed.
- No invented names, numbers, quotes, logos or dates. Missing content is marked as missing.
- A contrast failure is reported with its measured value. Colors chosen by a person change only when they agree.

## 6. Finish

1. Tab through it. Every stop visible, order makes sense, Escape closes.
2. 320px, the project's breakpoints, wide desktop, 200% zoom. The page checker, when it is installed: `node ~/.claude/skills/hallmark/scripts/sloplint.mjs <dir> --render`.
3. Light and dark, if both exist.
4. Real worst data: long names, zero items, thousands of items, a failed request.

Say what was checked and what was not. "It looks right in the code" is not a check of rendering.
