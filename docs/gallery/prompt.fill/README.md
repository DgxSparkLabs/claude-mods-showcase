# prompt.fill

| Before: plain Claude Code | After: `/show prompt.fill` |
|---|---|
| <img src="before.svg" width="400" alt="before"> | <img src="after.svg" width="400" alt="after"> |

![prompt.fill animation](recording.svg)

Puts text in the prompt box as the draft (`replace`, `append` or `insert`). The picture shows the box holding a draft the person did not type.

Shown here: picture of the call. Recorded by `gallery/blocks` (the mod in this repository): a plain moment first, then `/show prompt.fill` runs it.

Key code:

```tsx
await $.prompt.fill({ text: 'a draft the mod wrote' })
```
