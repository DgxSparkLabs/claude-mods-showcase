# TurnDuration

TurnDuration is the line that closes a turn in the transcript (`Baked for 3s`). A hook can change its word. In the picture the first turn ends with the stock word and the second with the mod's word; it needs two finished turns.

![TurnDuration](TurnDuration.svg)

The hook that draws it (the `/show TurnDuration` command turns it on; `/show off` clears it):

```tsx
on('ui.render', { component: 'TurnDuration' }, async ($, e, next) => {
  if (!is('TurnDuration')) return next(e)
  return next({ ...e, props: { ...e.props, word: 'TurnDuration (a mod wrote this word), done' } })
})
```
