# ui.blit

| Before: plain Claude Code | After: `/show ui.blit` |
|---|---|
| <img src="before.svg" width="400" alt="before"> | <img src="after.svg" width="400" alt="after"> |

![ui.blit animation](recording.svg)

Repaints a mounted Raster with new cells, or swaps a keyed Image, with no redraw of the interface. A timer calls it, so an animation does not cost a render pass. In the recording a 24 x 3 colour field is repainted 2 times a second.

Recorded by `gallery/blocks` (the mod in this repository): a plain moment first, then `/show ui.blit` draws it.

Key code:

```tsx
await $.ui.open({ id: 'blk', title: 'ui.blit', rows: 8 })   // the pane holds <Raster key="live" .../>
let n = 0
$.clock.every(500, () =>
  $.ui.blit({ requestId: 'blk', key: 'live', cells: field(24, 3, n++) }))
```
