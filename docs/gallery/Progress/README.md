# Progress

Reference entry: [`Progress`](../../DOLLAR_REFERENCE.md#ref-progress)

| Before: plain Claude Code | After: `/show Progress` |
|---|---|
| <img src="before.svg" width="400" alt="before"> | <img src="after.svg" width="400" alt="after"> |

![Progress animation](recording.svg)

A progress bar with a label and a value. A timer raises `value` from 0 to 1 in the recording; with no `value` the bar shows work of unknown length.

Recorded by `gallery/blocks` (the mod in this repository): a plain moment first, then `/show Progress` draws it.

Key code:

```tsx
const v = Math.min(1, tick / 10)   // tick grows from a timer
<Progress label="Indexing" value={v} max={1}
  valueText={`${Math.round(v * 100)}%`} color="magenta" />
<Progress label="Unknown end (no value)" />
```
