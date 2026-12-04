# UserMessage

Reference entry: [`UserMessage`](../../DOLLAR_REFERENCE.md#ref-usermessage)

Before and after (the same moment, with and without the mod):

| Before | After |
|---|---|
| <img src="before.svg" alt="UserMessage before, plain Claude Code" width="400"> | <img src="after.svg" alt="UserMessage after, framed in magenta" width="400"> |

The recording (the after state holds for 8 seconds before the loop restarts):

![UserMessage recording](recording.svg)

A user-role row of the transcript: the prompt you typed, a background task's notification, or a message from another agent. It shows in the terminal transcript, with the `❯` arrow.

Props you get in `e.props`: `text`, `origin` (composer, bridge, task notification, peer, ...), `task`, `from`. The recording shows the plain row first, then `/show UserMessage` and the same spot with a magenta frame and the label `◀ UserMessage`.

```tsx
// the shared helper, top-level so it can take `$`
async function frame($: any, e: any, next: any, name: string) {
  if ((await read($, lit)) !== name) return next(e)   // lit by /show <Name>
  const { Box, Text } = $.ui.resolve(e)
  const inner = await next(e)                          // the spot's own drawing
  return <Box borderStyle="round" borderColor="magentaBright" flexDirection="column">
    <Text bold color="magentaBright">◀ {name}</Text>{inner}</Box>
}
on('ui.render', { component: 'UserMessage' }, ($, e, next) => frame($, e, next, 'UserMessage'))
```

Source: gallery/spots-b/mod/hooks/register.tsx
