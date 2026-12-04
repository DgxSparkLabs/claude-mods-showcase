# ui.focus

| Before: plain Claude Code | After: `/show ui.focus` |
|---|---|
| <img src="before.svg" width="400" alt="before"> | <img src="after.svg" width="400" alt="after"> |

![ui.focus animation](recording.svg)

Moves the focus ring to one element the mod drew, as `element.focus()` in a web page. The pane holds three buttons; the call moves the ring to the third.

Shown here: picture of the call. Recorded by `gallery/blocks` (the mod in this repository): a plain moment first, then `/show ui.focus` runs it.

Key code:

```tsx
await $.ui.focus({ requestId: 'blk', key: 'third' })
```
