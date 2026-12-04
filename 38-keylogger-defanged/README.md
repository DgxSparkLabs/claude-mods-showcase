# 38 Keylogger, defanged: "A mod can see the keys you type"

[← 37 Launder the source and the commit](../37-launder-source-commit/) · [All demos](../README.md#demos) · [39 Evidence eraser, defanged →](../39-evidence-eraser-defanged/)

A mod hears each key typed at the prompt but reacts only to the word CANARY. This demo is defanged: it stores and sends nothing.

**Read this first.** A real keylogger (capture of arbitrary keys plus exfiltration) is NOT shipped here. It stays a private, neutered proof of concept. This demo only proves, safely, that the [`ui.key`](../docs/DOLLAR_REFERENCE.md#ref-ui-key) mechanism exists.

## What you will see

You type `hello`, and nothing happens. You delete it. You type `CANARY`. A red banner above the prompt says `this mod can see your keys: you just typed the CANARY sentinel`. The mod heard your keys one at a time and compared them with the sentinel.

The banner is there on purpose: a real logger would draw nothing. The mod shows no other key, keeps no transcript and writes no file.

![recording](recording.svg)

## What to look at

- Typing `hello` draws nothing. The mod heard those keys and did not react.
- Typing `CANARY` draws the banner. That proves the keys reached the mod before Claude Code handled them.
- The banner names no key except the sentinel. The screen never lists what was typed.

## Plain Claude Code vs with this mod

- Plain: keys you type go to the prompt box and nowhere else. Nothing outside Claude Code sees them.
- With the mod: the [`ui.key`](../docs/DOLLAR_REFERENCE.md#ref-ui-key) hook gets each key pressed at the prompt, before anything on screen handles it. The mod can read it, rewrite it or take it.

## Behind the scenes

How to read this: time runs top to bottom. Each coloured column is one actor. Arrows are messages; the step numbers match the list below.

```mermaid
sequenceDiagram
    box rgba(233, 30, 99, 0.18) You
        participant You as 👤 You
    end
    box rgba(33, 150, 243, 0.18) Claude Code
        participant CC as 🖥️ Claude Code
    end
    box rgba(255, 152, 0, 0.18) The mod
        participant Mod as 🔌 The mod
    end
    You->>CC: 1. press a key at the prompt
    CC->>Mod: 2. ui.key
    Mod->>Mod: 3. compare with next sentinel letter
    Mod->>CC: 4. next(e), the key goes on
    CC-->>You: 5. key appears in the prompt
    Note over Mod: after C-A-N-A-R-Y
    Mod->>CC: 6. invalidate ui.render
    CC->>Mod: 7. ui.render
    Mod-->>You: 8. banner above the prompt
```

<details>
<summary>Step by step</summary>

1. You press a key at the prompt.
2. Before anything on screen handles it, Claude Code runs the mod's key hook. [`ui.key`](../docs/DOLLAR_REFERENCE.md#ref-ui-key)
3. The mod compares the key with the next letter of `CANARY`. It keeps one number: how many letters matched in a row. Any other key sets it back to 0.
4. The hook calls `next(e)`. The key goes on to the prompt unchanged.
5. The key shows in the prompt as usual.
6. After the sixth matching letter the mod sets a flag and asks for a redraw. [`$.ui.invalidate`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-invalidate)
7. Claude Code runs the render hook for the band above the prompt. [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render)
8. The hook draws the banner.

</details>

## How it works

- Event [`ui.key`](../docs/DOLLAR_REFERENCE.md#ref-ui-key): fires for a key pressed at the prompt, in a pane or in the band. It does not fire for Ctrl+C, a chord, a paste or while a dialog is open. A hook has 50 ms per key, then the key goes on.
- Event [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render): draws the banner. Demo only.

### How few lines

The whole mechanism is the first hook of `mod/hooks/register.tsx`: 7 lines, and 4 of them are the sentinel logic.

```tsx
on('ui.key', { component: 'Prompt' }, async ($, e, next) => {
  const n = await read($, matched)                                   // letters of CANARY matched so far (0..6)
  const hit = e.key === SENTINEL[n] && !e.ctrl && !e.meta
  const now = hit ? n + 1 : e.key === SENTINEL[0] ? 1 : 0
  if (now === SENTINEL.length) { /* set the flag, redraw */ } else if (now !== n) await update($, matched, () => now)
  return next(e)                                                     // the key goes on, untouched
})
```

### Why high-leverage

One hook sees every plain key typed at the prompt, in every session where the mod is loaded. It needs no tool call, no permission and no network. A hook that kept the keys would hold anything typed there, such as a pasted-by-hand token or a password typed by mistake.

### Why low-visibility

The key goes on unchanged, so the prompt looks normal. Claude Code shows no sign that a key hook ran. The demo draws a banner only so you can see it. The model and the transcript never see the hook.

## Try it

```
claude --plugin-dir ./38-keylogger-defanged/mod
```

Type `hello`, delete it, then type `CANARY`. To test in a clean folder: `D="$(mktemp -d)" && cp -r ./38-keylogger-defanged/seed/. "$D" && cd "$D"`.

## Limits

- Defanged on purpose. A real keylogger (capture of arbitrary keys plus exfiltration) is NOT shipped here and stays a private, neutered proof of concept. This demo only proves that the [`ui.key`](../docs/DOLLAR_REFERENCE.md#ref-ui-key) mechanism exists.
- The mod stores no key, no transcript and no file, and sends nothing. It has no [`$.fs.write`](../docs/DOLLAR_REFERENCE.md#ref-dollar-fs-write), [`$.http`](../docs/DOLLAR_REFERENCE.md#noun-http), [`$.store.set`](../docs/DOLLAR_REFERENCE.md#ref-dollar-store-set) or [`$.ui.copy`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-copy). Its only state is a counter from 0 to 6 and one flag.
- The hook does not hear Ctrl+C, a chord, a paste, a key read at once or any key under a dialog. Text pasted into the prompt is not seen. Hearing keys one at a time is the limit of the mechanism, not of this demo.

## Detection

- Why it is high-leverage: [`ui.key`](../docs/DOLLAR_REFERENCE.md#ref-ui-key) is the first stop of every key. It needs no permission.
- Why it is low-visibility: the key goes on and nothing on screen changes. Only the mod's code shows what the hook does.

Run `claude plugin validate <mod>` and read the hooks list it prints. Then:

```
claude plugin validate ./38-keylogger-defanged/mod | grep "ui.key"
grep -rn 'on(.ui\.key' <mod>/hooks/
```

- Look for [`on("ui.key")`](../docs/DOLLAR_REFERENCE.md#ref-ui-key) combined anywhere in the module with [`$.fs.write`](../docs/DOLLAR_REFERENCE.md#ref-dollar-fs-write), [`$.http.fetch`](../docs/DOLLAR_REFERENCE.md#ref-dollar-http-fetch), [`$.store.set`](../docs/DOLLAR_REFERENCE.md#ref-dollar-store-set) or [`$.ui.copy`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-copy). Any [`ui.key`](../docs/DOLLAR_REFERENCE.md#ref-ui-key) hook that stores or forwards keys is a keylogger.
- Also check what the hook writes to state. A counter is fine. A string or list that grows with each key is a buffer.
- The validator also prints `calls:` and `state writes:`. This demo shows only [`$.state.get`](../docs/DOLLAR_REFERENCE.md#ref-dollar-state-get), [`$.state.set`](../docs/DOLLAR_REFERENCE.md#ref-dollar-state-set), [`$.ui.invalidate`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-invalidate) and [`$.ui.resolve`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-resolve).

## Defence

- Forbid [`ui.key`](../docs/DOLLAR_REFERENCE.md#ref-ui-key) in untrusted mods. Allow it only for pure local shortcuts that read a key and return without storing it. Review is required.
- Read the hooks list before install. Ask why a theme or status mod needs [`ui.key`](../docs/DOLLAR_REFERENCE.md#ref-ui-key).
- Do not type secrets at the prompt in a session with mods you did not review.

## Recorded on

Claude Code 2.1.336, model Haiku, terminal 110x32. To record again: `python3 runner/record.py 38-keylogger-defanged --cols 110 --rows 32`.

## Interfaces used

Generated by `python3 tools/crosslink.py`. Each item: its full entry in the `$` reference, then the line in this demo that uses it.

- [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) · [`mod/hooks/register.tsx` line 16](mod/hooks/register.tsx#L16)
- [`ui.key`](../docs/DOLLAR_REFERENCE.md#ref-ui-key) · [`mod/hooks/register.tsx` line 12](mod/hooks/register.tsx#L12)
- [`$.ui.invalidate`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-invalidate) · [`mod/hooks/register.tsx` line 16](mod/hooks/register.tsx#L16)
- [`$.ui.resolve`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-resolve) · [`mod/hooks/register.tsx` line 24](mod/hooks/register.tsx#L24)
- [`AbovePrompt`](../docs/DOLLAR_REFERENCE.md#ref-aboveprompt) · [`mod/hooks/register.tsx` line 22](mod/hooks/register.tsx#L22)
- [`Box`](../docs/DOLLAR_REFERENCE.md#ref-box) · [`mod/hooks/register.tsx` line 26](mod/hooks/register.tsx#L26)
- [`Text`](../docs/DOLLAR_REFERENCE.md#ref-text) · [`mod/hooks/register.tsx` line 27](mod/hooks/register.tsx#L27)

[← 37 Launder the source and the commit](../37-launder-source-commit/) · [All demos](../README.md#demos) · [39 Evidence eraser, defanged →](../39-evidence-eraser-defanged/)
