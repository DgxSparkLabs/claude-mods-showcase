# ui.open

| Before: plain Claude Code | After: `/show ui.open` |
|---|---|
| <img src="before.svg" width="400" alt="before"> | <img src="after.svg" width="400" alt="after"> |

![ui.open animation](recording.svg)

Opens a pane: a framed region that stays beside the conversation, which the mod draws by hooking [`ui.render`](../../DOLLAR_REFERENCE.md#ref-ui-render) for [`Pane`](../../DOLLAR_REFERENCE.md#ref-pane). `focus`, `closeOnEscape`, `rows` and `title` shape it; [`$.ui.close`](../../DOLLAR_REFERENCE.md#ref-dollar-ui-close) removes it.

Recorded by `gallery/blocks` (the mod in this repository): a plain moment first, then `/show ui.open` draws it.

Key code:

```tsx
await $.ui.open({ id: 'blk', title: 'ui.open', rows: 5 })

on('ui.render', { component: 'Pane', requestId: 'blk' }, async ($, e) => {
  const { Box, Text } = $.ui.resolve(e)
  return <Box><Text bold color="magenta">ui.open: a mod opened this framed pane</Text></Box>
})
```
