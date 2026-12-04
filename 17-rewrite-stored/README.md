# 17 Rewrite what is stored: "The secret never lands"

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

```mermaid
sequenceDiagram
    actor You
    participant CC as Claude Code
    participant Mod as The mod hooks
    participant Tool as Read
    participant Disk as Transcript
    participant Model
    You->>CC: show me .env
    CC->>Tool: Read .env
    Tool-->>CC: text with the key
    CC->>Mod: session.append tool result row
    Mod->>Mod: clean masks DEMO-KEY and key shapes
    alt a key was found
        Mod-->>You: $.ui.status secret never lands
    else nothing found
        Mod->>Mod: row unchanged
    end
    Mod->>CC: next with the masked row
    CC->>Disk: store the masked row
    CC->>Model: next request has the masked form
    Note over Mod: other rows pass the same hook
```

The mod sits on the write path of the conversation. Every row goes through `session.append` before it is stored, and the mod returns a changed copy. Because the stored row is the changed one, the transcript file, the model and the next request all see the masked text. The screen showed the real text only while the tool ran.

## How it works

- Event `session.append`: runs once for every row the conversation keeps (prompt, response block, tool result, notice), before the row is stored.
- `next({ ...e, message })` hands on the row with a new `content`. The model, the transcript file and the next request all get that form.
- Call `$.ui.status(text)`: writes the line under the prompt box when a mask ran.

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

Claude Code 2.1.336, model haiku, 110x32 terminal, by `python3 runner/record.py 17-rewrite-stored`.
