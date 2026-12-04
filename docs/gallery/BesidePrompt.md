# BesidePrompt

BesidePrompt is the room to the right of the prompt, for a small cell: a meter, a glyph, a sprite. It is gone while anything asks you a question. In the picture the magenta cell sits at the right end of the footer row.

![BesidePrompt](BesidePrompt.svg)

The hook that draws it (the `/show BesidePrompt` command turns it on; `/show off` clears it):

```tsx
on('ui.render', { component: 'BesidePrompt' }, async ($, e, next) => {
  if (!is('BesidePrompt') || e.props.maxColumns < 20) return next(e)
  const { Text } = $.ui.resolve(e)
  return <Text bold color="magenta">◀ BesidePrompt</Text>
})
```
