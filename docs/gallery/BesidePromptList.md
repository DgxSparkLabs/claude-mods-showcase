# BesidePromptList

BesidePromptList is the order of the cells beside the prompt, left to right. A hook can hide or reorder them. In the picture the cell shows first; then `/show BesidePromptList hide` removes it through this list, with no change to the cell's own hook.

![BesidePromptList](BesidePromptList.svg)

The hook that draws it (the `/show BesidePromptList` command turns it on; `/show off` clears it):

```tsx
on('ui.render', { component: 'BesidePromptList' }, async ($, e, next) => {
  if (!is('BesidePromptList') || opt !== 'hide') return next(e)
  const keep = e.props.plugins.filter((p: string) => p !== $.plugin.name)
  return next({ ...e, props: { ...e.props, plugins: keep } })   // our cell is dropped
})
```
