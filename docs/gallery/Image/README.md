# Image

Reference entry: [`Image`](../../DOLLAR_REFERENCE.md#ref-image)

Not shown in a terminal recording: a recording is text, and an Image needs the terminal graphics protocol, so the picture would not appear in an SVG.

A picture drawn over a box of cells: a PNG or raw RGBA bytes, or a file another process wrote. It needs a terminal with the kitty graphics protocol (kitty, Ghostty) or iTerm2 inline images; `alt` is drawn where the picture cannot be.

Key code:

```tsx
<Image key="logo" columns={20} rows={8} alt="logo"
  source={{ png: base64OfAPngFile }} />
// swap the picture at frame rate, no redraw:
$.ui.blit({ requestId, key: 'logo', source: { rgba, width, height } })
```
