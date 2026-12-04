# Placed

Placed is a row a mod puts at the end of the transcript with `$.ui.place`; it scrolls with the conversation and the mod draws it. In the picture the framed magenta row lands in the transcript after `/show Placed`.

![Placed](Placed.svg)

The hook that draws it (the `/show Placed` command turns it on; `/show off` clears it):

```tsx
await $.ui.place({ id: 'gal' })                              // in the /show command
on('ui.render', { component: 'Placed' }, async ($, e) => {
  const { Box, Text } = $.ui.resolve(e)
  return <Box borderStyle="round" borderColor="magenta" paddingX={1}><Text bold color="magenta">Placed: a row a mod put in the transcript</Text></Box>
})
```
