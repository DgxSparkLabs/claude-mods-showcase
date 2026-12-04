# SessionMode

Reference entry: [`SessionMode`](../../DOLLAR_REFERENCE.md#ref-sessionmode)

Before and after (the same moment, with and without the mod):

| Before | After |
|---|---|
| <img src="before.svg" alt="SessionMode before, plain Claude Code" width="400"> | <img src="after.svg" alt="SessionMode after, framed in magenta" width="400"> |

The recording (the after state holds for 8 seconds before the loop restarts):

![SessionMode recording](recording.svg)

SessionMode is the row of dim mode labels at the right of the prompt footer (`focus`, `memory paused`). A hook may add, drop or reword labels. In the picture the mod adds one label at the right end.

The hook that draws it (the `/show SessionMode` command turns it on; `/show off` clears it):

```tsx
on('ui.render', { component: 'SessionMode' }, async ($, e, next) => {
  if (!is('SessionMode')) return next(e)
  return next({ ...e, props: { ...e.props, modes: [...e.props.modes, '◀ SessionMode: mod label'] } })
})
```
