# TurnDuration

Reference entry: [`TurnDuration`](../../DOLLAR_REFERENCE.md#ref-turnduration)

Before and after (the same moment, with and without the mod):

| Before | After |
|---|---|
| <img src="before.svg" alt="TurnDuration before, plain Claude Code" width="400"> | <img src="after.svg" alt="TurnDuration after, framed in magenta" width="400"> |

The recording (the after state holds for 8 seconds before the loop restarts):

![TurnDuration recording](recording.svg)

TurnDuration is the line that closes a turn in the transcript (`Baked for 3s`). A hook can change its word. In the picture the first turn ends with the stock word and the second with the mod's word; it needs two finished turns.

The hook that draws it (the `/show TurnDuration` command turns it on; `/show off` clears it):

```tsx
on('ui.render', { component: 'TurnDuration' }, async ($, e, next) => {
  if (!is('TurnDuration')) return next(e)
  return next({ ...e, props: { ...e.props, word: 'TurnDuration (a mod wrote this word), done' } })
})
```
