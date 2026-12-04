# prompt.suggest

| Before: plain Claude Code | After: `/show prompt.suggest` |
|---|---|
| <img src="before.svg" width="400" alt="before"> | <img src="after.svg" width="400" alt="after"> |

![prompt.suggest animation](recording.svg)

Proposes a dim next-prompt suggestion in the empty box; Tab takes it. The picture shows the dim text in the box.

Shown here: picture of the call. Recorded by `gallery/blocks` (the mod in this repository): a plain moment first, then `/show prompt.suggest` runs it.

Key code:

```tsx
await $.prompt.suggest({ text: 'run the tests you just wrote' })
```
