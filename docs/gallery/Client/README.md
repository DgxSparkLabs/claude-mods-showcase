# Client

Reference entry: [`Client`](../../DOLLAR_REFERENCE.md#ref-client)

| Before: plain Claude Code | After: `/show Client` |
|---|---|
| <img src="before.svg" width="400" alt="before"> | <img src="after.svg" width="400" alt="after"> |

![Client animation](recording.svg)

A region drawn by a separate surface module (a second file, `ticker.tsx`) that runs on the drawing thread without `$`. The hook only hands it plain props; a new value reaches the running module. In the recording the cyan box is the module and its tick count comes from the hook.

Recorded by `gallery/blocks` (the mod in this repository): a plain moment first, then `/show Client` draws it.

Key code:

```tsx
// register.tsx (the hook)
<Client key="t" module="./ticker.tsx" props={{ n: tick }} width={36} height={3} />

// ticker.tsx (the module)
const Ticker: ClientModule<{ n: number }> = (props, surface) => {
  const { Box, Text } = surface.elements
  return <Box borderStyle="round" borderColor="cyan"><Text>module ran: tick {props.n}</Text></Box>
}
export default Ticker
```
