# AgentRow

One agent's row in the at-a-glance list under the prompt: a subagent or a teammate that runs now. It shows under the prompt while a background agent runs, and goes when it ends.

Props you get in `e.props`: `id`, `description`, `type`, `status`, `label`, `tokenCount`, `body`, `isHidden`. The recording shows the plain row first, then `/show AgentRow` and the same spot with a magenta frame and the label `◀ AgentRow`.

```tsx
on('ui.render', { component: 'AgentRow' }, async ($, e, next) => {
  if ((await read($, lit)) !== 'AgentRow') return next(e)
  const { Text } = $.ui.resolve(e)
  const p: any = e.props
  return <Text bold color="magentaBright">◀ AgentRow  {p.type}: {p.description} ({p.status})</Text>
})
```

Source: gallery/spots-b/mod/hooks/register.tsx
