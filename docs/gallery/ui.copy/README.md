# ui.copy

| Before: plain Claude Code | After: `/show ui.copy` |
|---|---|
| <img src="before.svg" width="400" alt="before"> | <img src="after.svg" width="400" alt="after"> |

![ui.copy animation](recording.svg)

Puts text on the clipboard of the surface, as `/copy` does. The terminal has no visible change, so the picture shows what the call returned in log rows (`isCopied`). It does not prove the paste: a headless recording has no system clipboard to read.

Shown here: picture of its effect. Recorded by `gallery/blocks` (the mod in this repository): a plain moment first, then `/show ui.copy` runs it.

Key code:

```tsx
const r = await $.ui.copy({ text: 'copied-by-ui.copy-7421' })   // { isCopied: true } or { isCopied: false, reason }
```
