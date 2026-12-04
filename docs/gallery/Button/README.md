# Button

Reference entry: [`Button`](../../DOLLAR_REFERENCE.md#ref-button)

| Before: plain Claude Code | After: `/show Button` |
|---|---|
| <img src="before.svg" width="400" alt="before"> | <img src="after.svg" width="400" alt="after"> |

![Button animation](recording.svg)

A pressable button. Its `hotkey` presses it from the keyboard while its pane has the focus, and `onPress` runs in the mod. In the recording the keys p and x are pressed: the count grows and a toast shows that onPress ran.

Recorded by `gallery/blocks` (the mod in this repository): a plain moment first, then `/show Button` draws it.

Key code:

```tsx
<Button key="b" hotkey="p" variant="primary"
  label={`p: press me (pressed ${pressed})`}
  onPress={() => {
    pressed++
    $.ui.toast(`Button onPress ran (${pressed})`)
    $.ui.invalidate('ui.render')
  }} />
<Button key="c" plain hotkey="x" label="plain variant, hotkey x" onPress={...} />
```
