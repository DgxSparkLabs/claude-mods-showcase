# Placeholder

Placeholder is the dim example text in a fresh, empty prompt box (`Try "fix lint errors"`). It shows only before the first message of a session, so the recording lights it from a file in the folder, not from a slash command. In the picture the example text changes while the box stays empty.

![Placeholder](Placeholder.svg)

The hook that draws it (the `/show Placeholder` command turns it on; `/show off` clears it):

```tsx
on('ui.render', { component: 'Placeholder' }, async ($, e, next) => {
  if (!is('Placeholder')) return next(e)
  return next({ ...e, props: { ...e.props, text: 'Placeholder: this example text came from a mod ◀' } })
})
```
