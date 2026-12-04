# ui.render

| Before: plain Claude Code | After: `/show ui.render` |
|---|---|
| <img src="before.svg" width="400" alt="before"> | <img src="after.svg" width="400" alt="after"> |

![ui.render animation](recording.svg)

Draws nothing on screen itself: inside a [`ui.render`](../../DOLLAR_REFERENCE.md#ref-ui-render) hook it draws another component of the mod and returns the element tree. The pane prints that tree as indented text. The picture shows that effect, not the call.

Shown here: picture of its effect. Recorded by `gallery/blocks` (the mod in this repository): a plain moment first, then `/show ui.render` runs it.

Key code:

```tsx
const tree = await $.ui.render({ plugin: 'blocks', component: 'card', props: { text: 'hello' } })
```
