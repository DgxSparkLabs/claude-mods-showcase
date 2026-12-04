# prompt.paint

| Before: plain Claude Code | After: `/show prompt.paint` |
|---|---|
| <img src="before.svg" width="400" alt="before"> | <img src="after.svg" width="400" alt="after"> |

![prompt.paint animation](recording.svg)

Colours ranges of the draft without changing it: no text, caret or undo entry. Here "bug" is red and bold, "fix" green and underlined, and a dim virtual text follows the draft.

Shown here: picture of the call. Recorded by `gallery/blocks` (the mod in this repository): a plain moment first, then `/show prompt.paint` runs it.

Key code:

```tsx
await $.prompt.paint({ text, decorations: [{ start: 10, end: 13, color: 'red', bold: true }] })
```
