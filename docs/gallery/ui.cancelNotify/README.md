# ui.cancelNotify

| Before: plain Claude Code | After: `/show ui.cancelNotify` |
|---|---|
| <img src="before.svg" width="400" alt="before"> | <img src="after.svg" width="400" alt="after"> |

![ui.cancelNotify animation](recording.svg)

Takes back an OS notification the mod raised with [`$.ui.notify`](../../DOLLAR_REFERENCE.md#ref-dollar-ui-notify) and a `key`. A terminal cannot show OS notifications, so the picture shows the mod's own log rows with what both calls returned (`isSent: false`: no host here to cancel it).

Shown here: picture of its effect. Recorded by `gallery/blocks` (the mod in this repository): a plain moment first, then `/show ui.cancelNotify` runs it.

Key code:

```tsx
await $.ui.notify('build finished', { key: 'gal' })
await $.ui.cancelNotify('gal')
```
