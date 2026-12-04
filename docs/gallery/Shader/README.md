# Shader

Reference entry: [`Shader`](../../DOLLAR_REFERENCE.md#ref-shader)

Not shown in a terminal recording: it is desktop and mobile only, and a terminal cannot draw it.

A GPU shader that draws on the desktop and mobile apps, for example behind the conversation. The shader file declares `values({...})` and the hook passes numbers to them. It cannot run in a terminal.

Key code:

```tsx
// in a render hook for the app's backdrop:
<Shader module="./beam.ts" values={{ speed: 0.6, glow: 0.8 }} />
// beam.ts declares which numbers it accepts, each with a range:
//   values({ speed: [0, 2], glow: [0, 1] })
```
