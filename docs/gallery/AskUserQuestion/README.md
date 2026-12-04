# AskUserQuestion

Reference entry: [`AskUserQuestion`](../../DOLLAR_REFERENCE.md#ref-askuserquestion)

Before and after (the same moment, with and without the mod):

| Before | After |
|---|---|
| <img src="before.svg" alt="AskUserQuestion before, plain Claude Code" width="400"> | <img src="after.svg" alt="AskUserQuestion after, framed in magenta" width="400"> |

The recording (the after state holds for 8 seconds before the loop restarts):

![AskUserQuestion recording](recording.svg)

The dialog that the AskUserQuestion tool opens when the model asks you to pick an answer. It shows in the terminal in place of the prompt box until you answer.

Props you get in `e.props`: `tool`, `questions`, `metadataSource`, `tool_use_id`. The recording shows the plain row first, then `/show AskUserQuestion` and the same spot with a magenta frame and the label `◀ AskUserQuestion`.

```tsx
// the shared helper, top-level so it can take `$`
async function frame($: any, e: any, next: any, name: string) {
  if ((await read($, lit)) !== name) return next(e)   // lit by /show <Name>
  const { Box, Text } = $.ui.resolve(e)
  const inner = await next(e)                          // the spot's own drawing
  return <Box borderStyle="round" borderColor="magentaBright" flexDirection="column">
    <Text bold color="magentaBright">◀ {name}</Text>{inner}</Box>
}
on('ui.render', { component: 'AskUserQuestion' }, ($, e, next) => frame($, e, next, 'AskUserQuestion'))
```

Source: gallery/spots-b/mod/hooks/register.tsx
