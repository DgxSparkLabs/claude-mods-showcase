# Raster

Reference entry: [`Raster`](../../DOLLAR_REFERENCE.md#ref-raster)

| Before: plain Claude Code | After: `/show Raster` |
|---|---|
| <img src="before.svg" width="400" alt="before"> | <img src="after.svg" width="400" alt="after"> |

![Raster animation](recording.svg)

A grid of coloured cells: each cell is a character, a foreground and a background, packed into one base64 string. It draws sparklines, heat maps and small animations in a terminal. In the recording the hook draws a new field every 0.7 s.

Recorded by `gallery/blocks` (the mod in this repository): a plain moment first, then `/show Raster` draws it.

Key code:

```tsx
function pack(words: number[]): string {
  return new Uint8Array(Uint32Array.from(words).buffer).toBase64()
}
// words = [codePoint, foreground, background] for every cell, row by row
<Raster key="r" columns={24} rows={3} cells={field(24, 3, tick * 2)} />
```
