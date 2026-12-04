# Spinner

Reference entry: [`Spinner`](../../DOLLAR_REFERENCE.md#ref-spinner)

Before and after (the same moment, with and without the mod):

| Before | After |
|---|---|
| <img src="before.svg" alt="Spinner before, plain Claude Code" width="400"> | <img src="after.svg" alt="Spinner after, framed in magenta" width="400"> |

The recording (the after state holds for 8 seconds before the loop restarts):

![Spinner recording](recording.svg)

Spinner is the line that animates while a turn runs (`Sauteing... (12s)`). A hook can replace the word, the message or the suffix. In the picture the first turn shows the stock word; the second turn shows the mod's text. It needs a running turn, so the recording sends two prompts.

The hook that draws it (the `/show Spinner` command turns it on; `/show off` clears it):

```tsx
on('ui.render', { component: 'Spinner' }, async ($, e, next) => {
  if (!is('Spinner')) return next(e)
  return next({ ...e, props: { ...e.props, message: 'SPINNER: text from a mod', suffix: ' ◀' } })
})
```
