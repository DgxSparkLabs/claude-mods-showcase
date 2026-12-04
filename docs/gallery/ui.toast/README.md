# ui.toast

| Before: plain Claude Code | After: `/show ui.toast` |
|---|---|
| <img src="before.svg" width="400" alt="before"> | <img src="after.svg" width="400" alt="after"> |

![ui.toast animation](recording.svg)

Shows a small box for a few seconds on the stack of plugin toasts in the top right corner, headed by the plugin name. `timeoutMs` sets how long it stays; `place: "bar"` puts it on the notification bar instead.

Recorded by `gallery/blocks` (the mod in this repository): a plain moment first, then `/show ui.toast` draws it.

Key code:

```tsx
$.ui.toast('ui.toast: mod box ◀', { timeoutMs: 9000 })
// as a line on the bar by the prompt:
$.ui.toast('saved', { place: 'bar', key: 'save' })
```
