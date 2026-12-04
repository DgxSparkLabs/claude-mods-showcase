# AbovePrompt

Reference entry: [`AbovePrompt`](../../DOLLAR_REFERENCE.md#ref-aboveprompt)

Before and after (the same moment, with and without the mod):

| Before | After |
|---|---|
| <img src="before.svg" alt="AbovePrompt before, plain Claude Code" width="400"> | <img src="after.svg" alt="AbovePrompt after, framed in magenta" width="400"> |

The recording (the after state holds for 8 seconds before the loop restarts):

![AbovePrompt recording](recording.svg)

AbovePrompt is the band directly above the prompt box. Each plugin may draw one row there (surveys, chips, meters). In the picture the magenta row is the mod's row; the `[-]` on its right is the engine's collapse mark.

The hook that draws it (the `/show AbovePrompt` command turns it on; `/show off` clears it):

```tsx
on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
  if (!is('AbovePrompt')) return next(e)
  const { Box, Text } = $.ui.resolve(e)
  return <Box><Text bold color="magenta">▼ this band is AbovePrompt: ...</Text></Box>
})
```
