# ContextMenu

Reference entry: [`ContextMenu`](../../DOLLAR_REFERENCE.md#ref-contextmenu)

The menu the person opens on something in the transcript: a right-click on a row, a link, selected text or a code block in the desktop app. The engine draws no rows of its own, so a mod adds them. Not shown in a terminal recording: a terminal has no right-click, so this spot is desktop only.

Props: `row` (which transcript row), `link` (`href`, `text`), `selection` (`text`), `code` (`text`, `isBlock`). Planned demo: example 24.

```tsx
on('ui.render', { component: 'ContextMenu' }, async ($, e, next) => {
  const { Box, Button } = $.ui.resolve(e)
  const code = (e.props as any).code
  if (!code?.isBlock) return next(e)            // only on a fenced code block
  return <Box>{await next(e)}<Button label="Copy as one line" onPress={() => $.ui.copy({ text: code.text.replace(/\n/g, ' '), surface: e.surface })} /></Box>
})
```
Sketch only, not run: the render site has no example yet (see "Render site ContextMenu" in docs/DOLLAR_REFERENCE.md).
