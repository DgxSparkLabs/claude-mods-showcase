# Markdown

Reference entry: [`Markdown`](../../DOLLAR_REFERENCE.md#ref-markdown)

| Before: plain Claude Code | After: `/show Markdown` |
|---|---|
| <img src="before.svg" width="400" alt="before"> | <img src="after.svg" width="400" alt="after"> |

![Markdown animation](recording.svg)

Rendered markdown, drawn the way an assistant reply is drawn: headings, bold, inline code, lists, tables and links come from one element and one string.

Recorded by `gallery/blocks` (the mod in this repository): a plain moment first, then `/show Markdown` draws it.

Key code:

```tsx
const MD = '# Markdown\nA **bold** word, `inline code` and a [link](https://example.com).\n\n- first item\n- second item\n\n| prop | meaning |\n|---|---|\n| text | the markdown |'
<Markdown text={MD} />
```
