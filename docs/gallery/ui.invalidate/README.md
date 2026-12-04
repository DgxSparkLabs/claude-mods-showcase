# ui.invalidate

| Before: plain Claude Code | After: `/show ui.invalidate` |
|---|---|
| <img src="before.svg" width="400" alt="before"> | <img src="after.svg" width="400" alt="after"> |

![ui.invalidate animation](recording.svg)

Asks the engine to redraw the mod's drawing, so a hook runs again and shows new content. Here a count in the pane rises each time the mod calls it.

Shown here: picture of the call. Recorded by `gallery/blocks` (the mod in this repository): a plain moment first, then `/show ui.invalidate` runs it.

Key code:

```tsx
$.ui.invalidate('ui.render')   // the ui.render hook runs again and draws the new count
```
