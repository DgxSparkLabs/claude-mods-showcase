# Box

Reference entry: [`Box`](../../DOLLAR_REFERENCE.md#ref-box)

| Before: plain Claude Code | After: `/show Box` |
|---|---|
| <img src="before.svg" width="400" alt="before"> | <img src="after.svg" width="400" alt="after"> |

![Box animation](recording.svg)

A layout container: it holds other elements and gives them direction, gaps, padding, a border and a background colour. It is the element every other block sits in. In the recording the border style and colour and the row or column direction change every few seconds.

Recorded by `gallery/blocks` (the mod in this repository): a plain moment first, then `/show Box` draws it.

Key code:

```tsx
const { Box, Text } = $.ui.resolve(e)
return (
  <Box flexDirection="row" borderStyle="round" borderColor="magenta" paddingX={2}>
    <Box backgroundColor="blue" paddingX={1}><Text>one</Text></Box>
    <Box backgroundColor="green" paddingX={1}><Text>two</Text></Box>
  </Box>
)
```
