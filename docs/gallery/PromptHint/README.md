# PromptHint

Reference entry: [`PromptHint`](../../DOLLAR_REFERENCE.md#ref-prompthint)

Before and after (the same moment, with and without the mod):

| Before | After |
|---|---|
| <img src="before.svg" alt="PromptHint before, plain Claude Code" width="400"> | <img src="after.svg" alt="PromptHint after, framed in magenta" width="400"> |

The recording (the after state holds for 8 seconds before the loop restarts):

![PromptHint recording](recording.svg)

PromptHint is the dim hint line under the prompt (`? for shortcuts`, `esc to interrupt`, mode pills). A hook may rewrite it or add a `tail`. In the picture the magenta text after the dot is the tail the mod added.

The hook that draws it (the `/show PromptHint` command turns it on; `/show off` clears it):

```tsx
on('ui.render', { component: 'PromptHint' }, async ($, e, next) => {
  if (!is('PromptHint')) return next(e)
  return next({ ...e, props: { ...e.props, tail: '◀ PromptHint: a mod added this tail' } })
})
```
