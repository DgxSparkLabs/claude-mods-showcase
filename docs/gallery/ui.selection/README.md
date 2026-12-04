# ui.selection

Not shown in a terminal recording: it reads text the person selected with the mouse in fullscreen, and a scripted recording cannot drag the mouse. Without a selection (fullscreen off, `-p`, or a surface that answers none) it returns `undefined`.

Returns what the person last selected: the text as a copy would take it, and the transcript row it lies in. It stays that answer until they select again, dismiss it, or their next prompt or command has run.

Key code:

```tsx
const selected = await $.ui.selection()   // { text, ... } or undefined
```
