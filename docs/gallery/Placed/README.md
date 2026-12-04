# Placed

Reference entry: [`Placed`](../../DOLLAR_REFERENCE.md#ref-placed)

Before and after (the same moment, with and without the mod):

| Before | After |
|---|---|
| <img src="before.svg" alt="Placed before, plain Claude Code" width="400"> | <img src="after.svg" alt="Placed after, framed in magenta" width="400"> |

The recording (the after state holds for 8 seconds before the loop restarts):

![Placed recording](recording.svg)

Placed is a row a mod puts at the end of the transcript with [`$.ui.place`](../../DOLLAR_REFERENCE.md#ref-dollar-ui-place); it scrolls with the conversation and the mod draws it. In the picture the framed magenta row lands in the transcript after `/show Placed`.

The hook that draws it (the `/show Placed` command turns it on; `/show off` clears it):

```tsx
await $.ui.place({ id: 'gal' })                              // in the /show command
on('ui.render', { component: 'Placed' }, async ($, e) => {
  const { Box, Text } = $.ui.resolve(e)
  return <Box borderStyle="round" borderColor="magenta" paddingX={1}><Text bold color="magenta">Placed: a row a mod put in the transcript</Text></Box>
})
```
