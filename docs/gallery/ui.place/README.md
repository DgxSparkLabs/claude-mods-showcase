# ui.place

| Before: plain Claude Code | After: `/show ui.place` |
|---|---|
| <img src="before.svg" width="400" alt="before"> | <img src="after.svg" width="400" alt="after"> |

![ui.place animation](recording.svg)

Places one row at the end of the transcript. The row scrolls with the conversation, and the mod draws it by hooking [`ui.render`](../../DOLLAR_REFERENCE.md#ref-ui-render) for [`Placed`](../../DOLLAR_REFERENCE.md#ref-placed).

Recorded by `gallery/blocks` (the mod in this repository): a plain moment first, then `/show ui.place` draws it.

Key code:

```tsx
await $.ui.place({ id: 'row1' })

on('ui.render', { component: 'Placed' }, async ($, e) => {
  const { Box, Text } = $.ui.resolve(e)
  return <Box borderStyle="round" borderColor="magenta"><Text bold>ui.place: a row a mod put in the transcript</Text></Box>
})
```
