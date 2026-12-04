# ToolResult

Reference entry: [`ToolResult`](../../DOLLAR_REFERENCE.md#ref-toolresult)

Before and after (the same moment, with and without the mod):

| Before | After |
|---|---|
| <img src="before.svg" alt="ToolResult before, plain Claude Code" width="400"> | <img src="after.svg" alt="ToolResult after, framed in magenta" width="400"> |

The recording (the after state holds for 8 seconds before the loop restarts):

![ToolResult recording](recording.svg)

The result block under a standalone tool row, drawn from the tool's own `output` (for Write: `Wrote 1 line to two.txt`). It shows under tools that are not folded into a group, such as Write and Edit.

Props you get in `e.props`: `tool`, `output`, `isErrored`, `isExpanded`. The recording shows the plain row first, then `/show ToolResult` and the same spot with a magenta frame and the label `◀ ToolResult`.

```tsx
// the shared helper, top-level so it can take `$`
async function frame($: any, e: any, next: any, name: string) {
  if ((await read($, lit)) !== name) return next(e)   // lit by /show <Name>
  const { Box, Text } = $.ui.resolve(e)
  const inner = await next(e)                          // the spot's own drawing
  return <Box borderStyle="round" borderColor="magentaBright" flexDirection="column">
    <Text bold color="magentaBright">◀ {name}</Text>{inner}</Box>
}
on('ui.render', { component: 'ToolResult' }, ($, e, next) => frame($, e, next, 'ToolResult'))
```

Source: gallery/spots-b/mod/hooks/register.tsx
