# SessionMode

SessionMode is the row of dim mode labels at the right of the prompt footer (`focus`, `memory paused`). A hook may add, drop or reword labels. In the picture the mod adds one label at the right end.

![SessionMode](SessionMode.svg)

The hook that draws it (the `/show SessionMode` command turns it on; `/show off` clears it):

```tsx
on('ui.render', { component: 'SessionMode' }, async ($, e, next) => {
  if (!is('SessionMode')) return next(e)
  return next({ ...e, props: { ...e.props, modes: [...e.props.modes, '◀ SessionMode: mod label'] } })
})
```
