# Components: which library, and toasts

## Contents

- How to choose
- The list
- Mistakes to catch
- Sonner: setup and calls
- Sonner: styling
- Sonner: troubleshooting

## How to choose

1. Name the task, not the library someone mentioned.
2. Look in `package.json`. What the project has, it keeps. A better alternative is a remark, not a replacement.
3. A native element or the project's own component first. A new dependency is proposed with its reason and added when the task or the person allows it, at an exact version, after reading its current documentation. The list is a set of starting picks from late 2026.
4. A simple control is a native element: `<select>`, `<dialog>`, `<details>`, `popover`.

## The list

| Task | Pick |
| --- | --- |
| Accessible dialogs, menus, popovers, selects | Base UI |
| Drawer, bottom sheet | Base UI Drawer |
| Command palette | cmdk |
| Toasts | Sonner |
| One-time code | input-otp |
| Springs, layout and exit animation | Motion |
| Changing numbers | NumberFlow |
| Text morphing | torph |
| Drag and drop | dnd kit |
| Long lists and big tables | Virtuoso |
| Charts | recharts; live streams: Liveline |
| Code highlighting | shiki |
| Social preview images | Satori |
| Theme without a flash | next-themes |
| Conditional classes; typed variants | clsx; cva |
| Shared client state | zustand |
| A globe | Cobe |

## Mistakes to catch

- A dropdown or dialog from `div` with hand-made focus.
- A thousand rows rendered at once.
- A modal for something an inline edit or side panel does better.
- An import that is not in the dependencies.
- Cards everywhere: a card is for a thing that is picked up, opened or compared.

## Sonner: setup and calls

One `<Toaster duration={5000} />` at the root: the built-in 4 seconds are short for reading. `toast()` from client code only: a server action returns a result, the client shows it.

| Want | Call |
| --- | --- |
| Message, with a second line | `toast('Title', { description })` |
| Success, error | `toast.success('…')`, `toast.error('…', { duration: Infinity, closeButton: true })` |
| Loading then result | `toast.promise(promise, { loading, success, error })` |
| Same by hand | `const id = toast.loading('Uploading…'); toast.success('Uploaded', { id })` |
| Action | `{ duration: Infinity, closeButton: true, action: { label: 'Undo', onClick } }`, `preventDefault()` keeps it open |
| Stay | `{ duration: Infinity }`, `toast.dismiss(id)` |
| Own markup, their stacking and swipe | `toast.custom((t) => <Row id={t} />)` |

`onDismiss` (closed by a person or code) and `onAutoClose` (time ran out) are separate. An error or a toast with an action does not disappear on a short timer. Nothing critical lives only in a toast.

## Sonner: styling

Climb only as far as needed: defaults (`richColors`, `theme="system"`) -> `toastOptions.style` -> `toastOptions.classNames` (each needs `!important`) -> `toast.custom()` wrapped in the project's own `toast()`. More than a few `!important`: go straight to the last.

## Sonner: troubleshooting

| Symptom | Cause and fix |
| --- | --- |
| Never appears | No `<Toaster />`, conditional render, or called on the server |
| Twice | Two Toasters, or an effect under StrictMode: call from the handler or pass a stable `id` |
| Classes ignored | Their styles win: `!important` or `toast.custom()` |
| No styles at all | Styles lost (Astro, view transitions): `import 'sonner/dist/styles.css'` |
| Unstyled in Shadow DOM | Styles are in `document.head`: copy them into the shadow root |
| Behind a modal, or cut off | An ancestor with `transform`, `filter` or `overflow`: move it to the root |
| Dark mode ignored | Default is light: `theme="system"` or the resolved theme |
| Success is gray | `richColors` |
| Never closes | The promise never settles, or `duration: Infinity` |
| Swipe goes the wrong way | It follows `position`: set `swipeDirections` |
| Shows in every Toaster | Give each an `id`, pass `toasterId` |
| Too close to the edge on phones | `mobileOffset` |
