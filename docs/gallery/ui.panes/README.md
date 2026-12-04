# ui.panes

| Before: plain Claude Code | After: `/show ui.panes` |
|---|---|
| <img src="before.svg" width="400" alt="before"> | <img src="after.svg" width="400" alt="after"> |

![ui.panes animation](recording.svg)

Draws nothing itself: it returns the list of the mod's open panes (id, title, shown, focused, placed). The mod opens two panes and prints what the call returned in the first one. The picture shows that effect, not the call.

Shown here: picture of its effect. Recorded by `gallery/blocks` (the mod in this repository): a plain moment first, then `/show ui.panes` runs it.

Key code:

```tsx
const list = await $.ui.panes()
// [{ id, title, isShown, isFocused, isPlaced }, ...]
```
