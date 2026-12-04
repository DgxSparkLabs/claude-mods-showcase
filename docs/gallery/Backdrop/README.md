# Backdrop

Reference entry: [`Backdrop`](../../DOLLAR_REFERENCE.md#ref-backdrop)

Backdrop is the session's backdrop, set with [`$.theme.set`](../../DOLLAR_REFERENCE.md#ref-dollar-theme-set): a drawing behind the conversation, with frosted panels over it. Only the desktop and mobile apps draw it; the terminal never does. Not shown in a terminal recording.

```tsx
await $.theme.set({ backdrop: { scene: 'dusk' } })      // names the scene
on('ui.render', { component: 'Backdrop' }, async ($, e) => {
  const { Box } = $.ui.resolve(e)
  return <Box />      // the mod draws the scene for e.props.scene here
})
```

The hook's props are `scene`, `plugin`, `glass` (blur, tint, opacity) and `overrideColorScheme`.
