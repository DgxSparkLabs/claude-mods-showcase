# ToolGroup

Reference entry: [`ToolGroup`](../../DOLLAR_REFERENCE.md#ref-toolgroup)

Before and after (the same moment, with and without the mod):

| Before | After |
|---|---|
| <img src="before.svg" alt="ToolGroup before, plain Claude Code" width="400"> | <img src="after.svg" alt="ToolGroup after, framed in magenta" width="400"> |

The recording (the after state holds for 8 seconds before the loop restarts):

![ToolGroup recording](recording.svg)

A run of tool calls that the transcript folds into one count line, such as `Read 3 files`. It shows for reads, searches and listings.

Props you get in `e.props`: `calls` (each with `tool`, `input`, `output`), `isActive`, `isExpanded`, `isCallsOnly`. The recording shows the plain row first, then `/show ToolGroup` and the same spot with a magenta frame and the label `◀ ToolGroup`.

```tsx
on('ui.render', { component: 'ToolGroup' }, async ($, e, next) => {
  // lit by /show ToolGroup: draw the folded line itself inside the frame
  return frame($, e, next, 'ToolGroup')
})
// a hook can also unfold it: next({ ...e, props: { ...e.props, isExpanded: true } })
```

Source: gallery/spots-b/mod/hooks/register.tsx
