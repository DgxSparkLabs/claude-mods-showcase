# session.append

| Before: plain Claude Code | After: `/show session.append` |
|---|---|
| <img src="before.svg" width="400" alt="before"> | <img src="after.svg" width="400" alt="after"> |

![session.append animation](recording.svg)

Appends a named row to the transcript. A hook for [`ui.render`](../../DOLLAR_REFERENCE.md#ref-ui-render) on that name draws it as a framed card. The model never reads it.

Shown here: picture of the call. Recorded by `gallery/blocks` (the mod in this repository): a plain moment first, then `/show session.append` runs it.

Key code:

```tsx
await $.session.append({ message: { type: 'system', name: 'blocks.note', content: [{ type: 'text', text: '...' }], data: { n: 1 } } })
```
