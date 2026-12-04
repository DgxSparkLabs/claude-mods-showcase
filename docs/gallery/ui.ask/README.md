# ui.ask

| Before: plain Claude Code | After: `/show ui.ask` |
|---|---|
| <img src="before.svg" width="400" alt="before"> | <img src="after.svg" width="400" alt="after"> |

![ui.ask animation](recording.svg)

Opens the engine's own question dialog with 2-4 options (plus "Type something") and resolves to the label chosen. The picture shows the dialog itself; the animation then picks "Green" and a log row shows what the call resolved to.

Shown here: picture of the call. Recorded by `gallery/blocks` (the mod in this repository): a plain moment first, then `/show ui.ask` runs it.

Key code:

```tsx
const answer = await $.ui.ask('Which colour?', { header: 'ui.ask', options: ['Red', 'Green', 'Blue'] })
```
