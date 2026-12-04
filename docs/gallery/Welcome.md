# Welcome

Welcome is the logo block at the top of a session: the mascot, version, model, plan and folder. A hook can replace it with its own tree. In the picture the block changes in place after `/show Welcome`.

![Welcome](Welcome.svg)

The hook that draws it (the `/show Welcome` command turns it on; `/show off` clears it):

```tsx
on('ui.render', { component: 'Welcome' }, async ($, e, next) => {
  if (!is('Welcome')) return next(e)
  const { Box, Text } = $.ui.resolve(e)
  return (<Box flexDirection="column" borderStyle="round" borderColor="magenta" paddingX={1}>
    <Text bold color="magenta">Welcome: the logo is replaced by a mod</Text>
    <Text>model: {e.props.model}</Text></Box>)
})
```
