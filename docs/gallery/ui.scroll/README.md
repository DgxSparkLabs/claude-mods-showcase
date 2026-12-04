# ui.scroll

| Before: plain Claude Code | After: `/show ui.scroll` |
|---|---|
| <img src="before.svg" width="400" alt="before"> | <img src="after.svg" width="400" alt="after"> |

![ui.scroll animation](recording.svg)

Scrolls a pane or band of the mod: here the pane starts at line 1 and the call moves it to its last line (`to: 'end'`). The animation shows the move; the after picture holds the end.

Shown here: picture of the call. Recorded by `gallery/blocks` (the mod in this repository): a plain moment first, then `/show ui.scroll` runs it.

Key code:

```tsx
await $.ui.scroll({ in: 'blk', to: 'end' })
```
