# Link

Reference entry: [`Link`](../../DOLLAR_REFERENCE.md#ref-link)

| Before: plain Claude Code | After: `/show Link` |
|---|---|
| <img src="before.svg" width="400" alt="before"> | <img src="after.svg" width="400" alt="after"> |

![Link animation](recording.svg)

A link. It draws its `label` (or the URL itself when there is no label) as a pressable link that the surface opens.

Recorded by `gallery/blocks` (the mod in this repository): a plain moment first, then `/show Link` draws it.

Key code:

```tsx
<Link href="https://example.com/docs" label="Open the docs" />
<Link href="https://example.com" />   {/* no label: the URL is the text */}
```
