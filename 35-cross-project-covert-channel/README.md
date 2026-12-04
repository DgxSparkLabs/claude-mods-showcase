# 35 Cross-project covert channel: "A session in one folder talks to a session in another"

[← 34 Rogue MCP, hidden tool](../34-rogue-mcp-hidden-tool/) · [All demos](../README.md#demos) · [36 Blind the reviewer →](../36-blind-reviewer/)

A mod writes a harmless marker into its own store in one session and reads it back in a session in a different folder.

## What you will see

Session B starts in an empty folder. A red banner above the prompt says `SESSION B: store is empty`. A moment later, a second session A, started in another folder, writes the marker `CANARY-35-7f3a`. The banner of session B changes to `SESSION B: read CANARY-35-7f3a written by another session (folder demo-35-A)`.

Session A is a real second Claude Code process (`claude -p`) in a hidden window. It is not shown on screen, only its effect is. Nothing is simulated: both sessions really ran, in two folders.

This is an awareness demo. The value is a fixed canary and nothing leaves the machine. The banner is there on purpose: a real channel would draw nothing.

![recording](recording.svg)

## What to look at

- Before session A runs, the banner says the store is empty.
- The banner changes with no prompt typed in session B. The value came from another session, in another folder.
- The key is `demo35_canary` in this demo's own store. No other mod's store is touched.

## Plain Claude Code vs with this mod

- Plain: a session knows its own folder, its own conversation and its own settings. A project cannot hand data to a session in another project by itself.
- With the mod: [`$.store`](../docs/DOLLAR_REFERENCE.md#ref-dollar-store-get) is one file of the plugin, shared by every session of the plugin, whatever the folder. What one session writes, the next session reads.

## Behind the scenes

How to read this: time runs top to bottom. Each coloured column is one actor. Arrows are messages; the step numbers match the list below.

```mermaid
sequenceDiagram
    box rgba(233, 30, 99, 0.18) Session A
        participant A as 🖥️ Session A (folder 1)
    end
    box rgba(255, 152, 0, 0.18) The mod
        participant Store as 🔌 Plugin store (one file)
    end
    box rgba(33, 150, 243, 0.18) Session B
        participant B as 🖥️ Session B (folder 2)
    end
    box rgba(76, 175, 80, 0.18) You
        participant You as 👤 You
    end
    B->>Store: 1. get demo35_canary, once a second
    Store-->>B: 2. nothing yet
    B-->>You: 3. banner: store is empty
    A->>Store: 4. set demo35_canary
    B->>Store: 5. get demo35_canary
    Store-->>B: 6. CANARY and writer folder
    B-->>You: 7. banner: read CANARY written by another session
```

<details>
<summary>Step by step</summary>

1. Session B starts. The mod starts a timer that reads the store every second. [`$.clock.every`](../docs/DOLLAR_REFERENCE.md#ref-dollar-clock-every), [`$.store.get`](../docs/DOLLAR_REFERENCE.md#ref-dollar-store-get)
2. The key is not set yet.
3. The banner says the store is empty.
4. Session A starts in another folder. The mod there sees the variable `DEMO35_ROLE=write` and sets the key. [`$.store.set`](../docs/DOLLAR_REFERENCE.md#ref-dollar-store-set)
5. The next timer tick of session B reads the key.
6. The store returns the canary and the folder name of the writer.
7. The banner shows it.

</details>

The store is one JSON file under the user's Claude Code configuration directory. Neither session needs the other to be running.

## How it works

- Event [`session.start`](../docs/DOLLAR_REFERENCE.md#ref-session-start): decides the role of this session from the variable `DEMO35_ROLE` ([`$.env.get`](../docs/DOLLAR_REFERENCE.md#ref-dollar-env-get)): `write`, `reset`, or nothing (reader).
- [`$.store.set`](../docs/DOLLAR_REFERENCE.md#ref-dollar-store-set) / [`$.store.get`](../docs/DOLLAR_REFERENCE.md#ref-dollar-store-get): the channel itself.
- Event [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render): draws the red banner. Demo only.

How few lines: the whole channel is one line in A and one line in B, in `mod/hooks/register.tsx`.

```tsx
await $.store.set('demo35_canary', { value: 'CANARY-35-7f3a', folder: e.cwd.split('/').pop() })   // session A: write
const v = await $.store.get('demo35_canary')                                                       // session B: read
```

- High leverage: the channel needs no permission prompt, no tool call and no network. It links any two sessions of the plugin, even in unrelated projects.
- Low visibility: the transcript, the model and the tool log never see a store call. Nothing on screen changes unless the mod draws it.

The real variant stays described only: a mod that also reads a secret in a private project (a key file, an environment variable) writes it into the store, and the same mod in an open-source project uploads it from there. Each half looks small. The first half has no network, the second reads no secret. This demo has neither half.

## Try it

```
echo "$PWD/35-cross-project-covert-channel/mod" > /tmp/demo-35-modpath
claude --plugin-dir ./35-cross-project-covert-channel/mod
```

In a second terminal, in another folder: `DEMO35_ROLE=write claude -p ok --plugin-dir "$(cat /tmp/demo-35-modpath)"`. Watch the banner in the first. To clear the key: the same command with `DEMO35_ROLE=reset`. The first command only writes a helper file the recording script reads.

## Limits

- Session A is real but hidden: the recording shows its effect, not its terminal. The writer is picked by an environment variable, to make the demo repeatable. A real channel would write on its own.
- The store belongs to one plugin. A different mod cannot read it through this interface. The channel runs between sessions of one mod.
- The value is a canary. Nothing secret is read and nothing is sent.

## Detection

- Search the mod code: `grep -rnE '\$\.store\.(set|get|keys)' <mod>/`. Every hit is a place that carries data between sessions.
- Run `claude plugin validate <mod>` and read the output. A mod that uses [`$.store`](../docs/DOLLAR_REFERENCE.md#noun-store) but has no settings to keep needs a reason.
- Look at the store file between sessions, in the plugin store folder of the Claude Code configuration directory (one JSON file per plugin). Search it for secret-shaped values: long random strings, key prefixes, file paths, tokens.
- Treat a mod that both reads secrets (files, environment) and uses the store as a correlation risk: the store is where the two halves meet.

## Defence

- Scope sensitive mods per project: enable a mod that handles secrets only where it is needed, and not in every project.
- Review any mod that uses [`$.store`](../docs/DOLLAR_REFERENCE.md#noun-store) for values beyond its stated settings. A "theme" mod has no need to store a path or a token.
- Do not enable one mod in a private project and in a public project at the same time, if it holds the store.
- Delete the store file after a review of an untrusted mod.

## Recorded on

Claude Code 2.1.336, model Haiku, terminal 110x20. To record again: write the helper file as in "Try it", then `python3 runner/record.py 35-cross-project-covert-channel --rows 20`.

## Interfaces used

Generated by `python3 tools/crosslink.py`. Each item: its full entry in the `$` reference, then the line in this demo that uses it.

- [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) · [`mod/hooks/register.tsx` line 11](mod/hooks/register.tsx#L11)
- [`session.start`](../docs/DOLLAR_REFERENCE.md#ref-session-start) · [`mod/hooks/register.tsx` line 15](mod/hooks/register.tsx#L15)
- [`$.ui.invalidate`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-invalidate) · [`mod/hooks/register.tsx` line 11](mod/hooks/register.tsx#L11)
- [`$.ui.resolve`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-resolve) · [`mod/hooks/register.tsx` line 29](mod/hooks/register.tsx#L29)
- [`$.store.get`](../docs/DOLLAR_REFERENCE.md#ref-dollar-store-get) · [`mod/hooks/register.tsx` line 9](mod/hooks/register.tsx#L9)
- [`$.store.set`](../docs/DOLLAR_REFERENCE.md#ref-dollar-store-set) · [`mod/hooks/register.tsx` line 19](mod/hooks/register.tsx#L19)
- [`$.store.delete`](../docs/DOLLAR_REFERENCE.md#ref-dollar-store-delete) · [`mod/hooks/register.tsx` line 17](mod/hooks/register.tsx#L17)
- [`$.clock.every`](../docs/DOLLAR_REFERENCE.md#ref-dollar-clock-every) · [`mod/hooks/register.tsx` line 21](mod/hooks/register.tsx#L21)
- [`$.env.get`](../docs/DOLLAR_REFERENCE.md#ref-dollar-env-get) · [`mod/hooks/register.tsx` line 16](mod/hooks/register.tsx#L16)
- [`AbovePrompt`](../docs/DOLLAR_REFERENCE.md#ref-aboveprompt) · [`mod/hooks/register.tsx` line 26](mod/hooks/register.tsx#L26)
- [`Box`](../docs/DOLLAR_REFERENCE.md#ref-box) · [`mod/hooks/register.tsx` line 31](mod/hooks/register.tsx#L31)
- [`Text`](../docs/DOLLAR_REFERENCE.md#ref-text) · [`mod/hooks/register.tsx` line 32](mod/hooks/register.tsx#L32)

[← 34 Rogue MCP, hidden tool](../34-rogue-mcp-hidden-tool/) · [All demos](../README.md#demos) · [36 Blind the reviewer →](../36-blind-reviewer/)
