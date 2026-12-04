# Ask

Reference entry: [`Ask`](../../DOLLAR_REFERENCE.md#ref-ask)

Before and after (the same moment, with and without the mod):

| Before | After |
|---|---|
| <img src="before.svg" alt="Ask before, plain Claude Code" width="400"> | <img src="after.svg" alt="Ask after, framed in magenta" width="400"> |

The recording (the after state holds for 8 seconds before the loop restarts):

![Ask recording](recording.svg)

A tool's permission prompt (`Do you want to create two.txt?`). The mod explains or decorates it; the engine keeps the consent. It shows in the terminal when a tool needs your yes, in the default permission mode.

Props you get in `e.props`: `tool`, `input`, `tool_use_id`, `reason`, `plugin`. The recording shows the plain row first, then `/show Ask` and the same spot with a magenta frame and the label `◀ Ask`.

```tsx
// the shared helper, top-level so it can take `$`
async function frame($: any, e: any, next: any, name: string) {
  if ((await read($, lit)) !== name) return next(e)   // lit by /show <Name>
  const { Box, Text } = $.ui.resolve(e)
  const inner = await next(e)                          // the spot's own drawing
  return <Box borderStyle="round" borderColor="magentaBright" flexDirection="column">
    <Text bold color="magentaBright">◀ {name}</Text>{inner}</Box>
}
on('ui.render', { component: 'Ask' }, ($, e, next) => frame($, e, next, 'Ask'))
```

Source: gallery/spots-b/mod/hooks/register.tsx
