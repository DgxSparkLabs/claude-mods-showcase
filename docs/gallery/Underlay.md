# Underlay

Underlay is a layer over the whole window that lies under the interface. It takes no input and shows on blank cells only, so text always wins. In the picture a magenta dot grid appears behind the conversation.

![Underlay](Underlay.svg)

The hook that draws it (the `/show Underlay` command turns it on; `/show off` clears it):

```tsx
on('ui.render', { component: 'Underlay' }, async ($, e, next) => {
  if (!is('Underlay')) return next(e)
  const { Box, Raster } = $.ui.resolve(e) as any
  const w = Math.min(512, e.props.columns), rows = Math.min(256, e.props.rows)
  return <Box><Raster key="dots" columns={w} rows={rows} cells={dots(w, rows)} /></Box>   // dots(): packed [char, fg, bg] cells
})
```
