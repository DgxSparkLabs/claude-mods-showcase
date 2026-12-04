# Text

Reference entry: [`Text`](../../DOLLAR_REFERENCE.md#ref-text)

| Before: plain Claude Code | After: `/show Text` |
|---|---|
| <img src="before.svg" width="400" alt="before"> | <img src="after.svg" width="400" alt="after"> |

![Text animation](recording.svg)

A run of text. Each prop changes how it looks: bold, italic, underline, strikethrough, inverse, dimColor, color and backgroundColor. Several Text runs sit side by side in one row.

Recorded by `gallery/blocks` (the mod in this repository): a plain moment first, then `/show Text` draws it.

Key code:

```tsx
<Text bold>bold </Text>
<Text italic>italic </Text>
<Text underline>underline </Text>
<Text strikethrough>strike </Text>
<Text inverse>inverse </Text>
<Text dimColor>dim </Text>
<Text color="cyan">color </Text>
<Text color="white" backgroundColor="magenta">backgroundColor</Text>
```
