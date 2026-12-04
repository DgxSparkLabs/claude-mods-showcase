# ToolProgress

Reference entry: [`ToolProgress`](../../DOLLAR_REFERENCE.md#ref-toolprogress)

Before and after (the same moment, with and without the mod):

| Before | After |
|---|---|
| <img src="before.svg" alt="ToolProgress before, plain Claude Code" width="400"> | <img src="after.svg" alt="ToolProgress after, framed in magenta" width="400"> |

The recording (the after state holds for 8 seconds before the loop restarts):

![ToolProgress recording](recording.svg)

One row of the live progress area under a running tool call. Today it is the dim pill `(ctrl+b to run in background)`. It shows only while a long call such as `sleep 9` runs, then it is gone.

Props you get in `e.props`: `tool_use_id`, `kind` (`background_hint`), `hint`. The recording shows the plain row first, then `/show ToolProgress` and the same spot with a magenta frame and the label `◀ ToolProgress`.

```tsx
on('ui.render', { component: 'ToolProgress' }, async ($, e, next) => {
  if ((await read($, lit)) !== 'ToolProgress') return next(e)
  const { Text } = $.ui.resolve(e)
  return <Text bold color="magentaBright">◀ ToolProgress  {(e.props as any).hint}</Text>
})
```

Source: gallery/spots-b/mod/hooks/register.tsx
