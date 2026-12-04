# Welcome

Reference entry: [`Welcome`](../../DOLLAR_REFERENCE.md#ref-welcome)

Before and after (the same moment, with and without the mod):

| Before | After |
|---|---|
| <img src="before.svg" alt="Welcome before, plain Claude Code" width="400"> | <img src="after.svg" alt="Welcome after, framed in magenta" width="400"> |

The recording (the after state holds for 8 seconds before the loop restarts):

![Welcome recording](recording.svg)

Welcome is the logo block at the top of a session: the mascot, version, model, plan and folder. A hook can replace it with its own tree. In the picture the block changes in place after `/show Welcome`.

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
