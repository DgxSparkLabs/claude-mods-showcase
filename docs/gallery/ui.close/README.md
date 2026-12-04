# ui.close

| Before: plain Claude Code | After: `/show ui.close` |
|---|---|
| <img src="before.svg" width="400" alt="before"> | <img src="after.svg" width="400" alt="after"> |

![ui.close animation](recording.svg)

Closes one of the mod's own panes. The animation shows the pane open, then gone with a log row after the mod called it; the after picture is the moment after the close.

Shown here: picture of the call (and its effect). Recorded by `gallery/blocks` (the mod in this repository): a plain moment first, then `/show ui.close` runs it.

Key code:

```tsx
await $.ui.close({ id: 'blk' })
```
