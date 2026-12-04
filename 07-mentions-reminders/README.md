# 07 @-mentions: "@ means what it means"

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

```mermaid
sequenceDiagram
    actor You
    participant CC as Claude Code
    participant Mod as The mod hooks
    participant Tool as sqlite3 and python3
    participant Model
    You->>CC: prompt with an at mention
    CC->>Mod: prompt.mention with the path
    alt path ends in .env
        Mod-->>CC: deny with a reason
    else path ends in .sqlite
        Mod->>Tool: $.process.run sqlite3 schema to a temp file
        Mod-->>CC: next with path of the schema text
    else path ends in .png
        Mod->>CC: next to read the picture as usual
        Mod->>Tool: $.process.run reads the PNG header
        Mod-->>CC: result plus one line of facts in context
    end
    CC->>Mod: prompt.attachment type todo_reminder
    Mod-->>CC: next with a one line reminder
    CC->>Model: prompt with the mention content
```

The mod sits where Claude Code resolves an at mention into content. It changes what an `@` points at, or what is added beside it, before the model reads anything. It never calls the model.

## How it works

- Event `prompt.mention`: fires once per `@path`, before the engine reads it. `next(e)` reads the file. `next({ ...e, path })` reads another file. `{ deny: reason }` reads nothing.
- Matcher `{ path: /\.env$/ }`: the hook runs only for paths that match.
- Call `$.process.run(argv)`: runs `sqlite3` and `python3` for the facts.
- Call `$.ui.status(text)`: writes the line under the prompt box.
- Event `prompt.attachment` with `{ type: 'todo_reminder' }`: the mod also cuts the engine's todo reminder to one line. This demo does not show it. The reminder only appears after a longer turn with a todo list, and the recording stays short. The code is in the mod and `claude plugin validate` accepts it, but the recording gives no proof that it fires.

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

`schemaFile` and `pngFacts` are top-level functions, because functions that take `$` must be.

Two limits seen while recording:

- The prompts say "Do not use any tools". Without that, Haiku read `.env` with its Read tool after the mention was refused. The mod guards the `@` path only. To block the tool path as well, add a `tool.call` hook.
- The seed `.env` holds placeholder values only.

## Try it

```
claude --plugin-dir ./07-mentions-reminders/mod
```

Run it in a copy of `seed/` and type `@app.sqlite`, `@logo.png` and `@.env`.

## Recorded on

Claude Code 2.1.336, model haiku, 110x44 terminal, by `python3 runner/record.py 07-mentions-reminders --rows 44`.
