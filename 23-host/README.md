# 23 The host: "A QR code, computed in WebAssembly"

[← 22 The model request itself](../22-model-request/) · [All demos](../README.md#demos) · [25 Version control, any system →](../25-version-control/)

Files, processes, network and WebAssembly, with no model and no tokens.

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
- With the mod: the mod runs `git` itself ([`$.process.run`](../docs/DOLLAR_REFERENCE.md#ref-dollar-process-run)), runs the encoder itself ([`$.wasm.compile`](../docs/DOLLAR_REFERENCE.md#ref-dollar-wasm-compile)) and draws the result as cells ([`Raster`](../docs/DOLLAR_REFERENCE.md#ref-raster)). It takes a few tens of milliseconds and costs nothing.
- The demo makes no network call. [`$.http.fetch`](../docs/DOLLAR_REFERENCE.md#ref-dollar-http-fetch), [`$.fs`](../docs/DOLLAR_REFERENCE.md#noun-fs) and [`$.mcp`](../docs/DOLLAR_REFERENCE.md#noun-mcp) belong to the same host layer and work the same way: the mod acts, the model does not.

## Behind the scenes

How to read this: time runs top to bottom. Each coloured column is one actor. Arrows are messages; the step numbers match the list below.

```mermaid
sequenceDiagram
    box rgba(233, 30, 99, 0.18) 👤 You
      participant You as 👤 You
    end
    box rgba(33, 150, 243, 0.18) 🖥️ Claude Code
      participant CC as 🖥️ Claude Code
    end
    box rgba(255, 152, 0, 0.18) 🔌 The mod
      participant Mod as 🔌 The mod
    end
    box rgba(76, 175, 80, 0.18) 🛠️ git program
      participant Git as 🛠️ git program
    end
    box rgba(76, 175, 80, 0.18) ⚙️ rs.wasm module
      participant Wasm as ⚙️ rs.wasm module
    end
    box rgba(0, 188, 212, 0.18) 🖼️ Screen
      participant Screen as 🖼️ Screen
    end
    You->>CC: 1. you type /qr
    CC->>Mod: 2. Claude Code passes the command to the mod - command.run
    alt no address typed
        Mod->>Git: 3. the mod asks git for the repository address - $.process.run
        Git-->>Mod: 4. git answers with the address
    end
    Mod->>Wasm: 5. the mod loads the WebAssembly module, first time only - $.wasm.compile
    Mod->>Wasm: 6. the mod sends the data bytes and asks for check bytes - ecc
    Wasm-->>Mod: 7. the module returns the check bytes
    Note over Mod: it builds the QR grid, tries 8 masks and packs half blocks
    Mod->>CC: 8. the mod opens a pane - $.ui.open
    CC->>Mod: 9. Claude Code asks what to draw in the pane - ui.render
    Mod-->>CC: 10. the mod answers with two text lines and a picture - Raster
    CC->>Screen: 11. Claude Code draws the pane
    Mod-->>CC: 12. the mod returns the line No model call - command.run
```

<details>
<summary>Step by step</summary>

1. You type the command, with or without a web address. `/qr`
2. Claude Code hands the command to the mod. No model is asked at all. [`command.run`](../docs/DOLLAR_REFERENCE.md#event-group-command)
3. With no address typed, the mod runs git with an argument list. There is no shell. [`$.process.run`](../docs/DOLLAR_REFERENCE.md#noun-process)
4. Git answers with the address of the `origin` remote, or fails if the folder has none. [`exitCode`](../docs/DOLLAR_REFERENCE.md#noun-process)
5. The mod compiles a small WebAssembly module once. WebAssembly is a compact program format that runs inside the host. [`$.wasm.compile`](../docs/DOLLAR_REFERENCE.md#noun-wasm)
6. The mod writes the data bytes into the module's memory. The module computes the Reed-Solomon check bytes that let a scanner fix errors. [`ecc`](../docs/DOLLAR_REFERENCE.md#noun-wasm)
7. The module hands the check bytes back. [`memory`](../docs/DOLLAR_REFERENCE.md#noun-wasm)
8. The mod opens a pane for the picture. [`$.ui.open`](../docs/DOLLAR_REFERENCE.md#noun-ui)
9. Claude Code asks the mod what to draw in the pane. [`ui.render`](../docs/DOLLAR_REFERENCE.md#event-group-ui)
10. The mod answers with two text lines and a [`Raster`](../docs/DOLLAR_REFERENCE.md#ref-raster), a grid of coloured cells. Each cell holds two QR modules. [`Raster`](../docs/DOLLAR_REFERENCE.md#element-raster)
11. Claude Code draws the pane on the screen. Esc closes it. [`Pane`](../docs/DOLLAR_REFERENCE.md#render-site-pane)
12. The mod gives the command its own output text. That text is the only reply, and it says no model was called. [`command.run`](../docs/DOLLAR_REFERENCE.md#event-group-command)

</details>

`/qr` is the command this mod adds. It draws a QR code of the repository address, or of a web address you type. `rs.wasm` is the small module that does the error-check maths. It was written by hand, and `tools/build_rs_wasm.py` builds it.

The mod answers a slash command on its own. The model is never asked. The host calls do the work. A child process finds the remote, a WebAssembly module makes the check bytes, and a [`Raster`](../docs/DOLLAR_REFERENCE.md#ref-raster) draws the picture.

## How it works

- Event [`session.start`](../docs/DOLLAR_REFERENCE.md#ref-session-start) and call [`$.command.register`](../docs/DOLLAR_REFERENCE.md#ref-dollar-command-register): add `/qr`.
- Event [`command.run`](../docs/DOLLAR_REFERENCE.md#ref-command-run) (matcher `command: 'qr'`): `e.args` is the text after `/qr`. With no argument the mod calls `$.process.run(['git', 'remote', 'get-url', 'origin'])`: no shell, an argument list. Then it calls [`$.ui.open`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-open) for the pane.
- Call [`$.wasm.compile('../wasm/rs.wasm')`](../docs/DOLLAR_REFERENCE.md#ref-dollar-wasm-compile), then `WebAssembly.instantiate`. The module exports `ecc(dataPtr, n, eccLen, outPtr)`, a Reed-Solomon encoder over GF(256). The mod writes the data bytes into the module's memory and reads the check bytes back.
- The rest of the QR code is plain code in `register.tsx`: byte mode bits, the matrix with finder, timing and alignment patterns, the zigzag placement, eight masks with a penalty score, format bits. It covers versions 1 to 4 at level L (up to 78 bytes).
- Event [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) for the [`Pane`](../docs/DOLLAR_REFERENCE.md#ref-pane): draws two text lines and a [`Raster`](../docs/DOLLAR_REFERENCE.md#ref-raster). Each cell is a `▀` with the upper module as foreground and the lower module as background. So one cell holds two modules, and the code stays square.
- `rs.wasm` has no toolchain behind it: `tools/build_rs_wasm.py` writes the bytes by hand. It was checked against a reference in Python and against a known test vector. `claude plugin validate` lists its imports (none) and exports.

Key lines in `mod/hooks/register.tsx`:

```tsx
const module = await $.wasm.compile('../wasm/rs.wasm')
rs = (await WebAssembly.instantiate(module, {})).exports
new Uint8Array(rs.memory.buffer, 2048, data.length).set(data)
rs.ecc(2048, data.length, eccLen, 4096)
```

`eccBytes` and `encode` take `$`. The API needs such helpers at the top level of the module, outside the hooks.

## Try it

```
git remote add origin https://github.com/octocat/Hello-World.git
claude --plugin-dir ./23-host/mod
```

Run `/qr`, then `/qr` followed by any address of up to 78 bytes. Esc closes the pane. To rebuild the module: `python3 23-host/tools/build_rs_wasm.py`.

## Limits

- The demo makes no network call, because it needs no endpoint.
- The pane is narrow, so the address wraps to two lines.

## Recorded on

Claude Code 2.1.336, model Haiku, terminal 110x44. To record again: `python3 runner/record.py 23-host --rows 44`.

## Interfaces used

Generated by `python3 tools/crosslink.py`. Each item: its full entry in the `$` reference, then the line in this demo that uses it.

- [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) · [`mod/hooks/register.tsx` line 176](mod/hooks/register.tsx#L176)
- [`command.run`](../docs/DOLLAR_REFERENCE.md#ref-command-run) · [`mod/hooks/register.tsx` line 161](mod/hooks/register.tsx#L161)
- [`session.start`](../docs/DOLLAR_REFERENCE.md#ref-session-start) · [`mod/hooks/register.tsx` line 156](mod/hooks/register.tsx#L156)
- [`$.ui.resolve`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-resolve) · [`mod/hooks/register.tsx` line 177](mod/hooks/register.tsx#L177)
- [`$.ui.open`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-open) · [`mod/hooks/register.tsx` line 172](mod/hooks/register.tsx#L172)
- [`$.command.register`](../docs/DOLLAR_REFERENCE.md#ref-dollar-command-register) · [`mod/hooks/register.tsx` line 157](mod/hooks/register.tsx#L157)
- [`$.process.run`](../docs/DOLLAR_REFERENCE.md#ref-dollar-process-run) · [`mod/hooks/register.tsx` line 165](mod/hooks/register.tsx#L165)
- [`$.wasm.compile`](../docs/DOLLAR_REFERENCE.md#ref-dollar-wasm-compile) · [`mod/hooks/register.tsx` line 17](mod/hooks/register.tsx#L17)
- [`Pane`](../docs/DOLLAR_REFERENCE.md#ref-pane) · [`mod/hooks/register.tsx` line 176](mod/hooks/register.tsx#L176)
- [`Box`](../docs/DOLLAR_REFERENCE.md#ref-box) · [`mod/hooks/register.tsx` line 181](mod/hooks/register.tsx#L181)
- [`Text`](../docs/DOLLAR_REFERENCE.md#ref-text) · [`mod/hooks/register.tsx` line 178](mod/hooks/register.tsx#L178)
- [`Raster`](../docs/DOLLAR_REFERENCE.md#ref-raster) · [`mod/hooks/register.tsx` line 184](mod/hooks/register.tsx#L184)

[← 22 The model request itself](../22-model-request/) · [All demos](../README.md#demos) · [25 Version control, any system →](../25-version-control/)
