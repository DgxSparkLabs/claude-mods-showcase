# Spinner

Spinner is the line that animates while a turn runs (`Sauteing... (12s)`). A hook can replace the word, the message or the suffix. In the picture the first turn shows the stock word; the second turn shows the mod's text. It needs a running turn, so the recording sends two prompts.

![Spinner](Spinner.svg)

The hook that draws it (the `/show Spinner` command turns it on; `/show off` clears it):

```tsx
on('ui.render', { component: 'Spinner' }, async ($, e, next) => {
  if (!is('Spinner')) return next(e)
  return next({ ...e, props: { ...e.props, message: 'SPINNER: text from a mod', suffix: ' ◀' } })
})
```
