# Data tables

## Structure

- A real `<table>` with `<caption>` (it may be visually hidden), `<thead>`, `<th scope="col">`, and `<th scope="row">` on the cell that names the row.
- `role="grid"` only for a spreadsheet: cells edited and walked with arrow keys. It brings the whole keyboard model. An ordinary table with buttons stays a table.
- Text at `text-align: start`, numbers at `end` with `tabular-nums` and the same number of decimals. The heading is aligned like its column. The unit goes in the heading.
- The first column identifies the row, actions come last. Row height 40-52px, 32-36px in dense tools.
- Hairlines between rows or generous space, not a full grid. A stripe only when rows are long and hard to follow.
- Status is plain text, with an icon if a second cue is needed.

## Sorting and filters

- The heading holds a `<button>`. `aria-sort="ascending"` or `"descending"` sits on the `<th>` of the sorted column only.
- The sorted column shows its arrow always, others on hover and focus, with the space reserved.
- While new data loads keep the old rows, dim them, and announce "12 results" in a polite live region.
- Empty after a filter: name the filter and offer to clear it.

## Selection and row actions

- Each checkbox has a name with the row in it: "Select invoice 1042". The one in the heading has the `indeterminate` state.
- The bar with bulk actions says the count and has its place reserved, so rows do not jump.
- Row actions are visible or appear on hover **and** `:focus-within`. On touch they are always reachable. Each name includes the row: "Delete invoice 1042".
- To open a row, put a link on its name. Making the whole `<tr>` clickable loses the keyboard and opening in a new tab.

## Width and stability

- Wrapper: `overflow-x: auto`, `tabindex="0"`, `role="region"`, a name. The cut edge shows that there is more.
- `table-layout: fixed` with chosen widths, or columns jump when data changes. A long value truncates with a way to the full text.
- Sticky heading: `position: sticky` on `th` with a solid background, and `scroll-padding-block-start` on the scroller.
- On a phone: keep comparison tables as tables that scroll with a sticky first column. A list of objects may become rows of two lines. `display: block` on table elements removes their meaning for screen readers.
- More than a few hundred rows: pages or virtualization, with the total count said in text.
