# StatusLine

Reference entry: [`StatusLine`](../../DOLLAR_REFERENCE.md#ref-statusline)

Before and after (the same moment, with and without the mod):

| Before | After |
|---|---|
| <img src="before.svg" alt="StatusLine before, plain Claude Code" width="400"> | <img src="after.svg" alt="StatusLine after, framed in magenta" width="400"> |

The recording (the after state holds for 8 seconds before the loop restarts):

![StatusLine recording](recording.svg)

The status line is the row under the prompt box, above the hint line. It is asked for even when you set no `statusLine` command, so a mod can write it. In the picture the magenta row appears after `/show StatusLine`.

The hook that draws it (the `/show StatusLine` command turns it on; `/show off` clears it):

```tsx
on('ui.render', { component: 'StatusLine' }, async ($, e, next) => {
  if (!is('StatusLine')) return next(e)
  const { Box, Text } = $.ui.resolve(e)
  return <Box><Text bold color="magenta">StatusLine: a mod wrote this line ◀</Text></Box>
})
```
