# CommandRow

Reference entry: [`CommandRow`](../../DOLLAR_REFERENCE.md#ref-commandrow)

Before and after (the same moment, with and without the mod):

| Before | After |
|---|---|
| <img src="before.svg" alt="CommandRow before, plain Claude Code" width="400"> | <img src="after.svg" alt="CommandRow after, framed in magenta" width="400"> |

The recording (the after state holds for 8 seconds before the loop restarts):

![CommandRow recording](recording.svg)

A command's row in the slash menu that opens when you type `/`. The hook draws the label where the name stands. It shows in the typeahead list above the prompt, one row for each command.

Props you get in `e.props`: `name`, `description`, `source`, `plugin`. The recording shows the plain row first, then `/show CommandRow` and the same spot with a magenta frame and the label `◀ CommandRow`.

```tsx
on('ui.render', { component: 'CommandRow' }, async ($, e, next) => {
  if ((await read($, lit)) !== 'CommandRow') return next(e)
  const { Text } = $.ui.resolve(e)
  return <Text bold color="magentaBright">{e.props.name} ◀ CommandRow</Text>
})
```

Source: gallery/spots-b/mod/hooks/register.tsx
