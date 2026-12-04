# CommandOutput

The output row a slash command printed under its echo, such as the lines of `/cost` (the demo uses its own `/note`) or the `text` a `command.run` hook answered. It shows in the transcript right under the `❯ /command` line.

Props you get in `e.props`: `command`, `args`, `text` (markdown), `isErrored`. The recording shows the plain row first, then `/show CommandOutput` and the same spot with a magenta frame and the label `◀ CommandOutput`.

```tsx
// the shared helper, top-level so it can take `$`
async function frame($: any, e: any, next: any, name: string) {
  if ((await read($, lit)) !== name) return next(e)   // lit by /show <Name>
  const { Box, Text } = $.ui.resolve(e)
  const inner = await next(e)                          // the spot's own drawing
  return <Box borderStyle="round" borderColor="magentaBright" flexDirection="column">
    <Text bold color="magentaBright">◀ {name}</Text>{inner}</Box>
}
on('ui.render', { component: 'CommandOutput' }, ($, e, next) => frame($, e, next, 'CommandOutput'))
```

Source: gallery/spots-b/mod/hooks/register.tsx
