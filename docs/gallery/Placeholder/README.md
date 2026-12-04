# Placeholder

Reference entry: [`Placeholder`](../../DOLLAR_REFERENCE.md#ref-placeholder)

Before and after (the same moment, with and without the mod):

| Before | After |
|---|---|
| <img src="before.svg" alt="Placeholder before, plain Claude Code" width="400"> | <img src="after.svg" alt="Placeholder after, framed in magenta" width="400"> |

The recording (the after state holds for 8 seconds before the loop restarts):

![Placeholder recording](recording.svg)

Placeholder is the dim example text in a fresh, empty prompt box (`Try "fix lint errors"`). It shows only before the first message of a session, so the recording lights it from a file in the folder, not from a slash command. In the picture the example text changes while the box stays empty.

The hook that draws it (the `/show Placeholder` command turns it on; `/show off` clears it):

```tsx
on('ui.render', { component: 'Placeholder' }, async ($, e, next) => {
  if (!is('Placeholder')) return next(e)
  return next({ ...e, props: { ...e.props, text: 'Placeholder: this example text came from a mod ◀' } })
})
```
