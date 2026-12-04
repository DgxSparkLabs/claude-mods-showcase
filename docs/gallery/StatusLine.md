# StatusLine

The status line is the row under the prompt box, above the hint line. It is asked for even when you set no `statusLine` command, so a mod can write it. In the picture the magenta row appears after `/show StatusLine`.

![StatusLine](StatusLine.svg)

The hook that draws it (the `/show StatusLine` command turns it on; `/show off` clears it):

```tsx
on('ui.render', { component: 'StatusLine' }, async ($, e, next) => {
  if (!is('StatusLine')) return next(e)
  const { Box, Text } = $.ui.resolve(e)
  return <Box><Text bold color="magenta">StatusLine: a mod wrote this line ◀</Text></Box>
})
```
