# CodeBlock

Reference entry: [`CodeBlock`](../../DOLLAR_REFERENCE.md#ref-codeblock)

Before and after (the same moment, with and without the mod):

| Before | After |
|---|---|
| <img src="before.svg" alt="CodeBlock before, plain Claude Code" width="400"> | <img src="after.svg" alt="CodeBlock after, framed in magenta" width="400"> |

The recording (the after state holds for 8 seconds before the loop restarts):

![CodeBlock recording](recording.svg)

One top-level fenced block of Claude's reply, such as a ```sh block. It shows inside the reply. It does not appear in a list, a quote or a tool's rows.

Props you get in `e.props`: `language`, `source`, `isClosed`. The recording shows the plain row first, then `/show CodeBlock` and the same spot with a magenta frame and the label `◀ CodeBlock`.

```tsx
// the shared helper, top-level so it can take `$`
async function frame($: any, e: any, next: any, name: string) {
  if ((await read($, lit)) !== name) return next(e)   // lit by /show <Name>
  const { Box, Text } = $.ui.resolve(e)
  const inner = await next(e)                          // the spot's own drawing
  return <Box borderStyle="round" borderColor="magentaBright" flexDirection="column">
    <Text bold color="magentaBright">◀ {name}</Text>{inner}</Box>
}
on('ui.render', { component: 'CodeBlock' }, ($, e, next) => frame($, e, next, 'CodeBlock'))
```

Source: gallery/spots-b/mod/hooks/register.tsx
