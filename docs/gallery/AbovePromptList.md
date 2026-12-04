# AbovePromptList

AbovePromptList is the whole stack of band rows once they have settled. A hook can wrap it, hide rows or reorder them. In the picture the mod wraps the stack in a magenta frame, and the row inside is the AbovePrompt row.

![AbovePromptList](AbovePromptList.svg)

The hook that draws it (the `/show AbovePromptList` command turns it on; `/show off` clears it):

```tsx
on('ui.render', { component: 'AbovePromptList' }, async ($, e, next) => {
  const { Box, Text } = $.ui.resolve(e)
  return (
    <Box flexDirection="column" borderStyle="round" borderColor="magenta" paddingX={1}>
      <Text bold color="magenta">AbovePromptList: this frame wraps every band row</Text>
      {await next(e)}   {/* the rows the engine would stack */}
    </Box>
  )
})
```
