# AssistantMessage

One block of Claude's reply: the words it wrote, or a summary of the words between two tool calls. It shows in the transcript after the `●` bullet.

Props you get in `e.props`: `text` (markdown), `isFirstOfReply`, `isSummary`, `onScreen`. The recording shows the plain row first, then `/show AssistantMessage` and the same spot with a magenta frame and the label `◀ AssistantMessage`.

```tsx
// the shared helper, top-level so it can take `$`
async function frame($: any, e: any, next: any, name: string) {
  if ((await read($, lit)) !== name) return next(e)   // lit by /show <Name>
  const { Box, Text } = $.ui.resolve(e)
  const inner = await next(e)                          // the spot's own drawing
  return <Box borderStyle="round" borderColor="magentaBright" flexDirection="column">
    <Text bold color="magentaBright">◀ {name}</Text>{inner}</Box>
}
on('ui.render', { component: 'AssistantMessage' }, ($, e, next) => frame($, e, next, 'AssistantMessage'))
```

Source: gallery/spots-b/mod/hooks/register.tsx
