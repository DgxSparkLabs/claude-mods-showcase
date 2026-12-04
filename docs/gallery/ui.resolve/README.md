# ui.resolve

| Before: plain Claude Code | After: `/show ui.resolve` |
|---|---|
| <img src="before.svg" width="400" alt="before"> | <img src="after.svg" width="400" alt="after"> |

![ui.resolve animation](recording.svg)

Draws nothing itself: it returns the building blocks (Box, Text, Button ...) a surface offers, for a hook to draw with. The pane lists the names the call returned. The picture shows that effect, not the call.

Shown here: picture of its effect. Recorded by `gallery/blocks` (the mod in this repository): a plain moment first, then `/show ui.resolve` runs it.

Key code:

```tsx
const { Box, Text } = $.ui.resolve(e)
```
