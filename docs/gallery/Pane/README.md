# Pane

Reference entry: [`Pane`](../../DOLLAR_REFERENCE.md#ref-pane)

Before and after (the same moment, with and without the mod):

| Before | After |
|---|---|
| <img src="before.svg" alt="Pane before, plain Claude Code" width="400"> | <img src="after.svg" alt="Pane after, framed in magenta" width="400"> |

The recording (the after state holds for 8 seconds before the loop restarts):

![Pane recording](recording.svg)

A pane is a framed region a mod opens with [`$.ui.open`](../../DOLLAR_REFERENCE.md#ref-dollar-ui-open) and draws itself; in this recording it docks as a framed column on the right of the transcript (it sits inline above the prompt when there is no room). In the picture the framed magenta text appears there after `/show Pane`.

The hook that draws it (the `/show Pane` command turns it on; `/show off` clears it):

```tsx
await $.ui.open({ id: 'gal', title: 'Pane', rows: 5 })        // in the /show command
on('ui.render', { component: 'Pane', requestId: 'gal' }, async ($, e) => {
  const { Box, Text } = $.ui.resolve(e)
  return <Box flexDirection="column"><Text bold color="magenta">Pane: a framed region a mod opened and drew</Text></Box>
})
```
