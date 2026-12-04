# ui.log

| Before: plain Claude Code | After: `/show ui.log` |
|---|---|
| <img src="before.svg" width="400" alt="before"> | <img src="after.svg" width="400" alt="after"> |

![ui.log animation](recording.svg)

Adds a line to the transcript, drawn like a system notice: dim, and never sent to the model. Use `{ to: "debug" }` to send it to the debug log only.

Recorded by `gallery/blocks` (the mod in this repository): a plain moment first, then `/show ui.log` draws it.

Key code:

```tsx
$.ui.log('ui.log: a mod added this line to the transcript')
$.ui.log('only for the debug log', { to: 'debug' })
```
