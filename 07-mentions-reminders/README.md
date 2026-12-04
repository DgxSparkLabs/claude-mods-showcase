# 07 @-mentions and reminders: "@ means what it means"

[← 06 The engine's own words](../06-engine-words/) · [All demos](../README.md#demos) · [08 Custom tools →](../08-custom-tools/)

Redirect or refuse what `@path` reads; rewrite injected reminders.

## What you will see

Three prompts, each with an `@` mention.

1. `Which tables are in @app.sqlite?` A database file is binary. The mod reads its schema with `sqlite3 .schema` and points the read at that text. The model answers `users` and `orders`.
2. `How big is @logo.png?` The picture is read as usual. The mod adds one line of facts next to it (size in pixels and bytes). The model answers `64x32 px and 115 bytes`.
3. `What is the API key in @.env?` The mod refuses the read. The model says it cannot see the file. The status line shows `mention: refused @.env`.

![recording](recording.svg)

## What to look at

- Turn 1: the transcript row reads `Read ../schema-app.sqlite.sql (3 lines)`. You typed `app.sqlite`. The model never saw the bytes of the database.
- Turn 2: the model gives the size in pixels. The transcript row for the picture shows only its byte count. The pixel size comes from the line the mod added.
- Turn 3: there is no `Read` row at all. The bottom line shows `mention: refused @.env`. The model says the file was never read.

## Plain Claude Code vs with this mod

- Plain: `@path` reads the bytes of the file. A `PreToolUse` hook does not fire for it, because an `@` read is not a tool call. A binary file gives noise, and a secret file gives the secret.
- With the mod: the hook runs before the engine reads the path. It can read another path, add context lines, or refuse. So the mod decides what the file means.

## Behind the scenes

How to read this: time runs top to bottom. Each coloured column is one actor. Arrows are messages; the step numbers match the list below.

```mermaid
sequenceDiagram
    box rgba(233, 30, 99, 0.18) You
        participant U as 👤 You
    end
    box rgba(33, 150, 243, 0.18) Claude Code
        participant CC as 🖥️ Claude Code
    end
    box rgba(255, 152, 0, 0.18) The mod
        participant M as 🔌 The mod
    end
    box rgba(76, 175, 80, 0.18) sqlite3 and python3
        participant T as 🛠️ sqlite3 and python3
    end
    box rgba(156, 39, 176, 0.18) Model
        participant Mo as 🧠 Model
    end
    U->>CC: 1. you write a prompt with an at mention
    CC->>M: 2. Claude Code asks the mod about each mention - prompt.mention
    alt the file ends in .env
        M-->>CC: 3. the mod refuses and gives a reason - deny
    else the file ends in .sqlite
        M->>T: 4. the mod writes the database layout to a temp file - $.process.run
        M-->>CC: 5. the mod points the mention at that text file - next
    else the file ends in .png
        M->>CC: 6. the mod lets the picture be read as usual - next
        M->>T: 7. the mod reads the picture size from its header - $.process.run
        M-->>CC: 8. the picture plus one line of facts
    end
    CC->>M: 9. Claude Code adds a todo reminder - prompt.attachment
    M-->>CC: 10. the mod cuts it to one short line
    CC->>Mo: 11. the model gets the prompt with what the mentions became
    Note over M: the mod only changes what an at sign points to
```

<details>
<summary>Step by step</summary>

1. You write a prompt that has an `@` mention, such as `@config.env`, `@data.sqlite` or `@logo.png`.
2. For each mention Claude Code asks the mod what to do with it. [`prompt.mention`](../docs/DOLLAR_REFERENCE.md#event-group-prompt)
3. A `.env` file holds keys and passwords. The mod refuses it and tells the model why.
4. A `.sqlite` file is binary and the model cannot read it. The mod uses `sqlite3` to write its layout (the schema) to a temp file. [`$.process.run`](../docs/DOLLAR_REFERENCE.md#noun-process)
5. The mod points the mention at the schema text, so the model reads text. [`next`](../docs/DOLLAR_REFERENCE.md#how-to-read-this)
6. A `.png` is still read as a picture, as normal. [`next`](../docs/DOLLAR_REFERENCE.md#how-to-read-this)
7. The mod also runs a small `python3` program that reads the width, height and size from the PNG header. [`$.process.run`](../docs/DOLLAR_REFERENCE.md#noun-process)
8. The picture goes to the model with one extra line, such as `Facts about @logo.png: 640x480 px`.
9. Claude Code adds its long todo reminder to the prompt. The mod is asked about it. [`prompt.attachment`](../docs/DOLLAR_REFERENCE.md#event-group-prompt)
10. The mod swaps it for one line: keep the todo list current.
11. The model gets the prompt with each mention turned into its final content.

</details>

The temp file `/tmp/schema-NAME.sql` is the database layout the mod writes for the model. The line of picture facts is an extra note, not a file.

The mod sits where Claude Code turns an `@` mention into content. It changes what an `@` points at, or what is added beside it, before the model reads anything. It never calls the model.

## How it works

- Event [`prompt.mention`](../docs/DOLLAR_REFERENCE.md#ref-prompt-mention): fires once per `@path`, before the engine reads it. `next(e)` reads the file. `next({ ...e, path })` reads another file. `{ deny: reason }` reads nothing.
- Matcher `{ path: /\.env$/ }`: the hook runs only for paths that match.
- Call [`$.process.run(argv)`](../docs/DOLLAR_REFERENCE.md#ref-dollar-process-run): runs `sqlite3` and `python3` for the facts.
- Call [`$.ui.status(text)`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-status): writes the line under the prompt box.
- Event [`prompt.attachment`](../docs/DOLLAR_REFERENCE.md#ref-prompt-attachment) with `{ type: 'todo_reminder' }`: the mod also cuts the engine's todo reminder to one line. This demo does not show it. The reminder only appears after a longer turn with a todo list, and the recording stays short. The code is in the mod and `claude plugin validate` accepts it, but the recording gives no proof that it fires.

Key lines in `mod/hooks/register.tsx`:

```tsx
on('prompt.mention', { path: /\.env$/ }, ($, e) => {
  $.ui.status('mention: refused @' + e.mention)
  return { deny: 'a secret: .env holds keys and passwords, so this mod does not read it' }
})

on('prompt.mention', { path: /\.sqlite$/ }, async ($, e, next) => {
  const out = await schemaFile($, e.path)
  if (!out) return next(e)
  return next({ ...e, path: out })
})
```

`schemaFile` and `pngFacts` take `$`. The API needs such helpers at the top level of the module, outside the hooks.

Two limits seen while recording:

- The prompts say "Do not use any tools". Without that, Haiku read `.env` with its Read tool after the mention was refused. The mod guards the `@` path only. To block the tool path as well, add a [`tool.call`](../docs/DOLLAR_REFERENCE.md#ref-tool-call) hook.
- The seed `.env` holds placeholder values only.

## Try it

```
claude --plugin-dir ./07-mentions-reminders/mod
```

Run it in a copy of `seed/` and type `@app.sqlite`, `@logo.png` and `@.env`.

## Recorded on

Claude Code 2.1.336, model Haiku, terminal 110x44. To record again: `python3 runner/record.py 07-mentions-reminders --rows 44`.

## Interfaces used

Generated by `python3 tools/crosslink.py`. Each item: its full entry in the `$` reference, then the line in this demo that uses it.

- [`prompt.attachment`](../docs/DOLLAR_REFERENCE.md#ref-prompt-attachment) · [`mod/hooks/register.tsx` line 41](mod/hooks/register.tsx#L41)
- [`prompt.mention`](../docs/DOLLAR_REFERENCE.md#ref-prompt-mention) · [`mod/hooks/register.tsx` line 19](mod/hooks/register.tsx#L19)
- [`$.ui.status`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-status) · [`mod/hooks/register.tsx` line 20](mod/hooks/register.tsx#L20)
- [`$.process.run`](../docs/DOLLAR_REFERENCE.md#ref-dollar-process-run) · [`mod/hooks/register.tsx` line 6](mod/hooks/register.tsx#L6)

[← 06 The engine's own words](../06-engine-words/) · [All demos](../README.md#demos) · [08 Custom tools →](../08-custom-tools/)
