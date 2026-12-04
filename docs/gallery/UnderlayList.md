# UnderlayList

UnderlayList is the order of the underlay layers, first on top. A hook can hide or reorder layers. In the picture the dot grid shows first; then `/show UnderlayList hide` removes it through this list.

![UnderlayList](UnderlayList.svg)

The hook that draws it (the `/show UnderlayList` command turns it on; `/show off` clears it):

```tsx
on('ui.render', { component: 'UnderlayList' }, async ($, e, next) => {
  if (!is('UnderlayList') || opt !== 'hide') return next(e)
  const keep = e.props.plugins.filter((p: string) => p !== $.plugin.name)
  return next({ ...e, props: { ...e.props, plugins: keep } })   // our layer is dropped
})
```
