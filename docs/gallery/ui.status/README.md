# ui.status

| Before: plain Claude Code | After: `/show ui.status` |
|---|---|
| <img src="before.svg" width="400" alt="before"> | <img src="after.svg" width="400" alt="after"> |

![ui.status animation](recording.svg)

Pins one line of text under the prompt, next to the engine's own notices, until the next call replaces it. Calling it with `undefined` clears the line.

Recorded by `gallery/blocks` (the mod in this repository): a plain moment first, then `/show ui.status` draws it.

Key code:

```tsx
$.ui.status('ui.status: this line is pinned under the prompt by a mod ◀')
$.ui.status(undefined)   // clear it
```
