# Input

Reference entry: [`Input`](../../DOLLAR_REFERENCE.md#ref-input)

| Before: plain Claude Code | After: `/show Input` |
|---|---|
| <img src="before.svg" width="400" alt="before"> | <img src="after.svg" width="400" alt="after"> |

![Input animation](recording.svg)

A text field. `onInput` runs on every keystroke and `onSubmit` on Enter, so a mod can react while the person types. In the recording "hello world" is typed and the line under the field echoes what `onInput` heard; Enter raises a toast.

Recorded by `gallery/blocks` (the mod in this repository): a plain moment first, then `/show Input` draws it.

Key code:

```tsx
<Input key="i" label="name " placeholder="type here" submitLabel="send" autoFocus
  onInput={(v: string) => { typed = v; $.ui.invalidate('ui.render') }}
  onSubmit={(v: string) => $.ui.toast(`onSubmit: ${v}`)} />
<Text dimColor>onInput heard: "{typed}"</Text>
```
