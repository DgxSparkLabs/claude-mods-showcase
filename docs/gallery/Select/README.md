# Select

Reference entry: [`Select`](../../DOLLAR_REFERENCE.md#ref-select)

| Before: plain Claude Code | After: `/show Select` |
|---|---|
| <img src="before.svg" width="400" alt="before"> | <img src="after.svg" width="400" alt="after"> |

![Select animation](recording.svg)

A choice list. The person opens it, moves with the arrow keys and picks with Enter; `onSelect` receives the option value. In the recording the pick goes Haiku, Opus, Haiku and the line below shows what `onSelect` got.

Recorded by `gallery/blocks` (the mod in this repository): a plain moment first, then `/show Select` draws it.

Key code:

```tsx
<Select key="s" label="model " value={picked} autoFocus
  options={[{ value: 'haiku', label: 'Haiku' }, { value: 'sonnet', label: 'Sonnet' }, { value: 'opus', label: 'Opus' }]}
  onSelect={(v: string) => { picked = v; $.ui.invalidate('ui.render') }} />
```
