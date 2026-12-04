# Code

Reference entry: [`Code`](../../DOLLAR_REFERENCE.md#ref-code)

| Before: plain Claude Code | After: `/show Code` |
|---|---|
| <img src="before.svg" width="400" alt="before"> | <img src="after.svg" width="400" alt="after"> |

![Code animation](recording.svg)

A code view with syntax colours and an optional line-number gutter. `format="diff"` reads unified-diff hunks and draws add and remove colouring. In the recording it switches from source to diff every few seconds.

Recorded by `gallery/blocks` (the mod in this repository): a plain moment first, then `/show Code` draws it.

Key code:

```tsx
<Code source={CODE} language="js" startLine={1} />
// the same element reading a diff:
<Code source={DIFF} language="js" startLine={1} format="diff" />
```
