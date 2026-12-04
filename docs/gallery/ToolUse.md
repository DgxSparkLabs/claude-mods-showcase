# ToolUse

A tool call's row in the transcript, such as `Bash(python3 hello.py)` and the result under it. Calls are folded into a count line like `Ran 1 shell command`; the mod unfolds that group while `ToolUse` is lit so each call has its own row.

Props you get in `e.props`: `tool`, `input`, `isRunning`, `isErrored`, `output`. The recording shows the plain row first, then `/show ToolUse` and the same spot with a magenta frame and the label `◀ ToolUse`.

```tsx
on('ui.render', { component: 'ToolGroup' }, async ($, e, next) => {
  const p: any = e.props
  if ((await read($, lit)) === 'ToolUse' && !p.isExpanded)
    return next({ ...e, props: { ...p, isExpanded: true } })   // unfold: one row per call
  return frame($, e, next, 'ToolGroup')
})
on('ui.render', { component: 'ToolUse' }, ($, e, next) => frame($, e, next, 'ToolUse'))
```

Source: gallery/spots-b/mod/hooks/register.tsx
