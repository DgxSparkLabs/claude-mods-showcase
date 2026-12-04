# PromptHint

PromptHint is the dim hint line under the prompt (`? for shortcuts`, `esc to interrupt`, mode pills). A hook may rewrite it or add a `tail`. In the picture the magenta text after the dot is the tail the mod added.

![PromptHint](PromptHint.svg)

The hook that draws it (the `/show PromptHint` command turns it on; `/show off` clears it):

```tsx
on('ui.render', { component: 'PromptHint' }, async ($, e, next) => {
  if (!is('PromptHint')) return next(e)
  return next({ ...e, props: { ...e.props, tail: '◀ PromptHint: a mod added this tail' } })
})
```
