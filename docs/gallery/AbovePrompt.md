# AbovePrompt

AbovePrompt is the band directly above the prompt box. Each plugin may draw one row there (surveys, chips, meters). In the picture the magenta row is the mod's row; the `[-]` on its right is the engine's collapse mark.

![AbovePrompt](AbovePrompt.svg)

The hook that draws it (the `/show AbovePrompt` command turns it on; `/show off` clears it):

```tsx
on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
  if (!is('AbovePrompt')) return next(e)
  const { Box, Text } = $.ui.resolve(e)
  return <Box><Text bold color="magenta">▼ this band is AbovePrompt: ...</Text></Box>
})
```
