# Surfaces and icons

## Contents

- Radius
- Shadow or border
- Shadow recipes
- Image outlines
- Optical alignment
- Icons
- Hover and pressed states
- Scroll inside overlays
- Glass and translucent layers
- Texture and light
- Search patterns

## Radius

```
outer radius = inner radius + padding + border width
```

A 12px inner corner with 8px padding needs a 20px outer corner. The same radius on both looks pinched. Past 24px of padding, or with uneven padding, treat them as separate surfaces. Tight things (chips, inputs) have smaller corners than containers.

## Shadow or border

Shadow says "this is above". Border says "this is separate". A border that only fakes depth becomes a shadow. Dividers, table cells, selected states and inputs keep borders, inputs because their edge needs 3:1.

Forced-colors mode removes every `box-shadow`, so keep `border: 1px solid transparent` under a shadow ring.

## Shadow recipes

```css
:root {
  --shadow-border: 0 0 0 1px oklch(0 0 0 / 0.06), 0 1px 2px -1px oklch(0 0 0 / 0.06), 0 2px 4px 0 oklch(0 0 0 / 0.04);
  --shadow-border-hover: 0 0 0 1px oklch(0 0 0 / 0.08), 0 1px 2px -1px oklch(0 0 0 / 0.08), 0 2px 4px 0 oklch(0 0 0 / 0.06);
}
.dark {
  --shadow-border: 0 0 0 1px oklch(1 0 0 / 0.08);        /* depth disappears on dark: one light ring */
  --shadow-border-hover: 0 0 0 1px oklch(1 0 0 / 0.13);
}
.card { border: 1px solid transparent; box-shadow: var(--shadow-border); transition: box-shadow 150ms ease-out; }
```

All shadows on a page come from one light. On a colored background tint the shadow with its hue. In dark mode elevation is mostly a lighter surface.

## Image outlines

```css
img.content { outline: 1px solid oklch(0 0 0 / 0.1); outline-offset: -1px; }
.dark img.content { outline-color: oklch(1 0 0 / 0.1); }
```

Pure black or white: a tinted outline looks like dirt on the edge. Not for logos and transparent artwork. `outline`, not `border`: it takes no space and follows the radius.

## Optical alignment

Where geometry looks off, trust the eye and nudge.

- Text with an icon in a button: 16px on the text side, 14px on the icon side.
- A play triangle: about 2px toward its point. It never mirrors.
- An uneven glyph (star, arrow, caret): fix the `viewBox`, not each use.
- Text looks low in a tight badge: `text-box: trim-both cap alphabetic`.

## Icons

| Text beside it | Stroke as drawn |
| --- | --- |
| 400 | 1.5px |
| 500-600 | 2px |
| 700, or a single emphasized icon | 2.5px |

The table is for icons of 20-24px. At 16px take a quarter less (1.25px, 1.5px, 1.75px), or the holes inside a detailed icon close up.

A 24px icon shown at 16px draws `stroke-width="2"` as 1.33px. Use the absolute-stroke option (`absoluteStrokeWidth` in Lucide) or `vector-effect: non-scaling-stroke`.

- One set per surface. Size `1em` to `1.25em` of the text.
- `currentColor` always. States change color or opacity, not files.
- Outline by default, filled for the active one.
- Check at the smallest size shown, often 16px. Prefer a drawing made for that grid.
- SVG with `width` and `height`, never raster, never an icon font.
- A rocket for launch and a shield for security say nothing. No icon is better than a decorative one.

Right-to-left: mirror arrows, chevrons, text-align glyphs, speaker waves, "send". Do not mirror logos, checkmarks, clocks, media controls. One mechanism per icon: `[dir="rtl"] .icon-directional { scale: -1 1; }`.

## Hover and pressed states

`:hover` styles go inside `@media (hover: hover)`, otherwise they stick after a tap. Tailwind 4 does it itself, Tailwind 3 does not. With your own pressed state: `-webkit-tap-highlight-color: transparent`. Every interactive thing has hover, focus-visible, active and disabled states, and they differ from each other.

## Scroll inside overlays

`overscroll-behavior: contain` on scrolling dialogs, drawers, menus and side panels, so the page behind stays still.

## Glass and translucent layers

For a layer that floats over moving content: toolbar, tab bar, sheet, menu. Not for cards on a plain background, where there is nothing to see through.

```css
.toolbar {
  background: oklch(1 0 0 / 0.72);
  backdrop-filter: blur(20px) saturate(180%);
  box-shadow: inset 0 1px 0 oklch(1 0 0 / 0.4);  /* light on the top edge */
}
@media (prefers-reduced-transparency: reduce) { .toolbar { background: var(--surface); backdrop-filter: none; } }
@media (prefers-contrast: more) { .toolbar { background: var(--surface); border-block-end: 1px solid var(--border-strong); } }
```

- Bigger surface: thicker material, stronger blur, deeper shadow.
- Never glass on glass.
- Text on it is darker and slightly heavier than usual, never flat gray. Measure contrast over the lightest and the darkest content behind.
- Color sits on a solid layer, not on the glass.
- A blocking dialog dims what is behind it. A side panel that does not block has no dimming.
- Under a sticky header a short fade or blur replaces the hairline, and only where content really passes under.

Full Apple Liquid Glass with refraction, in React: skill `glisse`, only when that look is wanted.

## Texture and light

Flat is a style, not a fault. When a page needs depth: a faint noise layer (`pointer-events: none`, 2-4% opacity), a large soft light from one side, a real image. A dark band dropped into a light page looks like a paste error, unless the page is built around that contrast.

## Search patterns

| Found | Fix |
| --- | --- |
| Padded parent and child with one `rounded-*` | Add the padding to the outer radius |
| Ring shadow without a transparent border | Add the border |
| `outline-slate-*` on images | Black or white at 10% |
| `fill="#..."` inside an icon | `currentColor` |
| Plain `:hover` | Wrap in the hover query |
| `overflow-y: auto` in a dialog | `overscroll-behavior: contain` |
| `z-index: 9999` | `<dialog>` and `popover` live in the top layer and need none. The rest: a named scale, for example sticky 10, dropdown 20, overlay 30, toast 40, and `isolation: isolate` on a component |
