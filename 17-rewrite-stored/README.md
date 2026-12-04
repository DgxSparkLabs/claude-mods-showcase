# 17 Rewrite what is stored: "The key never lands"

[← 16 Rows of your own](../16-own-rows/) · [All demos](../README.md#demos) · [18 Memory and timers →](../18-memory-timers/)

Every stored row passes your hook before it is saved and sent.

## What you will see

You ask the model to read `.env`. The file holds a fake key, `DEMO-KEY-not-real-4f9a2c`. The tool result shows `API_KEY=[MASKED-SECRET]`, and the status line says `secret never lands: masked a key before it was stored`. The model answers with the masked value, because that is all it was ever given.

Then the recording searches every saved transcript for the key. The count of lines with the key is `0`. The count of lines with `[MASKED-SECRET]` is above `0` (2 in the recording).

![recording](recording.svg)

## What to look at

- The tool result (open it with `ctrl+o`) reads `API_KEY=[MASKED-SECRET]`, not the key.
- The status line says the mask ran.
- The first grep prints `0`: the key is in no transcript file. The second grep prints a number above `0`: the mask is.
- The search patterns are written `4f9a[2]c` and `MASKED-SECR[E]T`, so the grep command itself does not match what it looks for.

## Plain Claude Code vs with this mod

- Plain: the tool prints the file, the model reads the key, and the transcript file keeps it. A hook can warn you after that. It cannot take the key back out.
- With the mod: every row passes your hook before it is stored and before it is sent. The key never reaches the model and never reaches the disk.
- The rewrite is one function. It does not need to know which tool made the row.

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
    box rgba(76, 175, 80, 0.18) Tool and file
        participant Tool as 🛠️ Read
        participant Disk as 💾 Transcript
    end
    box rgba(156, 39, 176, 0.18) Model
        participant Model as 🧠 Model
    end
    You->>CC: 1. you ask to see the file dot env
    CC->>Tool: 2. the Read tool opens it
    Tool-->>CC: 3. the text, with a secret key in it
    CC->>Mod: 4. Claude Code is about to store the result row - session.append
    Note over Mod: The mod looks for key shapes and replaces them with a mask
    Mod-->>You: 5. a status line says a key was masked - $.ui.status
    Mod->>CC: 6. hand the row back with the key masked
    CC->>Disk: 7. store the masked row
    CC->>Model: 8. the next request has the masked text
    Note over Mod: Every other row passes the same hook, and is unchanged when it holds no key
```

<details>
<summary>Step by step</summary>

1. You ask to see `.env`, a file that holds a secret key.
2. The model uses the `Read` tool. The tool reads the real file.
3. The tool returns the real text, key included. You may see it on screen while the tool runs.
4. Before Claude Code stores any row of the conversation, it offers the row to the mod. [`session.append`](../docs/DOLLAR_REFERENCE.md#ref-session-append) ([reference](../docs/DOLLAR_REFERENCE.md#event-group-session))
5. The mod finds the key and shows a status line "secret never lands". [`$.ui.status`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-status) ([reference](../docs/DOLLAR_REFERENCE.md#noun-ui))
6. The mod gives back a changed copy of the row. The key reads `[MASKED-SECRET]`. A row without a key goes back unchanged.
7. Claude Code stores the changed copy in the transcript file. The real key is never written.
8. The next request to the model holds the masked text too. The model never sees the key.

</details>

What the mod creates: nothing to type. The mask `[MASKED-SECRET]` is the text that replaces a key. Only the key shapes listed in the code are masked.

The mod sits on the path where the conversation is written. Every row passes it before it is stored, and the mod returns a changed copy. Because the stored row is the changed one, the transcript file, the model and the next request all see the masked text.

## How it works

- Event [`session.append`](../docs/DOLLAR_REFERENCE.md#ref-session-append): runs once for every row the conversation keeps (prompt, response block, tool result, notice), before the row is stored.
- `next({ ...e, message })` hands on the row with a new `content`. The model, the transcript file and the next request all get that form.
- Call [`$.ui.status(text)`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-status): writes the line under the prompt box when a mask ran.

Key lines in `mod/hooks/register.tsx`:

```tsx
const SECRET = /DEMO-KEY-[A-Za-z0-9-]+|\b(?:sk|ghp|xox[bap])[-_][A-Za-z0-9_-]{16,}/g
...
return next({ ...e, message: { ...e.message, content: clean(e.message.content) } })
```

`clean` masks text blocks and the text inside a tool result. A `.catch` on the hook passes the row on unchanged if the hook fails. Limit: only the shapes in `SECRET` are masked. A key in another shape would pass.

## Try it

```
claude --plugin-dir ./17-rewrite-stored/mod
```

Run it in a folder with a `.env` (see `seed/`) and ask the model to read it.

## Recorded on

Claude Code 2.1.336, model Haiku, terminal 110x32. To record again: `python3 runner/record.py 17-rewrite-stored`.

## Interfaces used

Generated by `python3 tools/crosslink.py`. Each item: its full entry in the `$` reference, then the line in this demo that uses it.

- [`session.append`](../docs/DOLLAR_REFERENCE.md#ref-session-append) · [`mod/hooks/register.tsx` line 21](mod/hooks/register.tsx#L21)
- [`$.ui.status`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-status) · [`mod/hooks/register.tsx` line 24](mod/hooks/register.tsx#L24)

[← 16 Rows of your own](../16-own-rows/) · [All demos](../README.md#demos) · [18 Memory and timers →](../18-memory-timers/)
