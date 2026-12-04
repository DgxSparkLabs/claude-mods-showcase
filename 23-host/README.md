# 23 The host: "/qr"

## What you will see

You type `/qr`. The mod asks git for the remote of this folder (`https://github.com/octocat/Hello-World.git`) and a pane opens beside the chat. It shows the address, the line "version 3, 29x29 modules, 15 check bytes by WebAssembly, 0 tokens", and a black-and-white QR code made of half-block cells. The chat line says "No model call." You press Esc and type `/qr https://example.org/docs`: the pane shows a smaller code (version 2, 25x25) for that address.

![recording](recording.svg)

## What to look at

- The square in the pane. It is a real QR code: a phone camera reads it. We decoded the screen of a run with OpenCV and got back `https://github.com/octocat/Hello-World.git`.
- The pane line "15 check bytes by WebAssembly". The error-correction bytes of the code come from a 606-byte `.wasm` file in the mod, not from JavaScript.
- The chat line "No model call." and the pane text "0 tokens". The model never runs in this demo.
- The second code: a typed address replaces the git remote and the code gets smaller.

## Plain Claude Code vs with this mod

- Plain: to get the remote, the model must call a shell tool, and the answer is text. A QR code needs a program the model has to write or find, then run through the shell; you pay tokens and wait for each step.
- With the mod: the mod runs `git` itself (`$.process.run`), runs the encoder itself (`$.wasm.compile`) and draws the result as cells (`Raster`). It takes a few tens of milliseconds and costs nothing.
- The demo makes no network call. `$.http.fetch`, `$.fs` and `$.mcp` belong to the same host layer and work the same way: the mod acts, the model does not.

## Behind the scenes

```mermaid
sequenceDiagram
    actor You
    participant CC as Claude Code
    participant Mod as The mod (hooks)
    participant Git as git process
    participant Wasm as rs.wasm
    participant Screen
    You->>CC: types /qr
    CC->>Mod: command.run (command qr, args)
    alt no argument
        Mod->>Git: $.process.run git remote get-url origin
        Git-->>Mod: exitCode and stdout (the URL)
    end
    Mod->>Wasm: $.wasm.compile, then instantiate (first time only)
    Mod->>Wasm: ecc(data bytes) writes into its memory
    Wasm-->>Mod: check bytes
    Note over Mod: builds the matrix, tries 8 masks, packs half blocks
    Mod->>CC: $.ui.open (pane qr)
    CC->>Mod: ui.render (Pane)
    Mod-->>CC: two Text lines and a Raster
    CC->>Screen: draws the pane
    Mod-->>CC: command text "No model call."
```

The mod answers a slash command on its own. The model is never asked: `command.run` is answered by the hook, and the answer is shown as the command's output. The host calls do the work: a child process for the remote, a WebAssembly module for the check bytes, a `Raster` for the picture.

## How it works

- Event `session.start` and call `$.command.register`: add `/qr`.
- Event `command.run` (matcher `command: 'qr'`): `e.args` is the text after `/qr`. With no argument the mod calls `$.process.run(['git', 'remote', 'get-url', 'origin'])`: no shell, an argument list. Then it calls `$.ui.open` for the pane.
- Call `$.wasm.compile('../wasm/rs.wasm')`, then `WebAssembly.instantiate`. The module exports `ecc(dataPtr, n, eccLen, outPtr)`, a Reed-Solomon encoder over GF(256). The mod writes the data bytes into the module's memory and reads the check bytes back.
- The rest of the QR code is plain code in `register.tsx`: byte mode bits, the matrix with finder, timing and alignment patterns, the zigzag placement, eight masks with a penalty score, format bits. It covers versions 1 to 4 at level L (up to 78 bytes).
- Event `ui.render` for the `Pane`: draws two text lines and a `Raster`. Each cell is a `▀` with the upper module as foreground and the lower module as background, so one cell holds two modules and the code stays square.
- `rs.wasm` has no toolchain behind it: `tools/build_rs_wasm.py` writes the bytes by hand. It was checked against a reference in Python and against a known test vector. `claude plugin validate` lists its imports (none) and exports.

Key lines in `mod/hooks/register.tsx`:

```tsx
const module = await $.wasm.compile('../wasm/rs.wasm')
rs = (await WebAssembly.instantiate(module, {})).exports
new Uint8Array(rs.memory.buffer, 2048, data.length).set(data)
rs.ecc(2048, data.length, eccLen, 4096)
```

`eccBytes` and `encode` are top-level functions, because functions that take `$` must be.

Deviations from the plan: no network call (the demo keeps to what needs no endpoint). The pane is narrow, so the address wraps to two lines.

## Try it

```
git remote add origin https://github.com/octocat/Hello-World.git
claude --plugin-dir ./23-host/mod
```

Run `/qr`, then `/qr` followed by any address of up to 78 bytes. Esc closes the pane. To rebuild the module: `python3 23-host/tools/build_rs_wasm.py`.

## Recorded on

Claude Code 2.1.336, model haiku, 110x44 terminal, by `python3 runner/record.py 23-host --rows 44`.
