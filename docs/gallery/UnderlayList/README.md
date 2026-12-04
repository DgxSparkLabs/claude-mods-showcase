# UnderlayList

Reference entry: [`UnderlayList`](../../DOLLAR_REFERENCE.md#ref-underlaylist)

Before and after (the same moment, with and without the mod):

| Before | After |
|---|---|
| <img src="before.svg" alt="UnderlayList before, plain Claude Code" width="400"> | <img src="after.svg" alt="UnderlayList after, framed in magenta" width="400"> |

The recording (the after state holds for 8 seconds before the loop restarts):

![UnderlayList recording](recording.svg)

UnderlayList is the order of the underlay layers, first on top. A hook can hide or reorder layers. In the picture the dot grid shows first; then `/show UnderlayList hide` removes it through this list.

The hook that draws it (the `/show UnderlayList` command turns it on; `/show off` clears it):

```tsx
on('ui.render', { component: 'UnderlayList' }, async ($, e, next) => {
  if (!is('UnderlayList') || opt !== 'hide') return next(e)
  const keep = e.props.plugins.filter((p: string) => p !== $.plugin.name)
  return next({ ...e, props: { ...e.props, plugins: keep } })   // our layer is dropped
})
```
