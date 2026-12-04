# 04 Turns from outside: Drop box

## What you will see

A folder called `inbox/` is watched by the mod. Nobody types anything in the main session. A stack trace file lands in `inbox/` and the session starts a turn on its own: "A file arrived in inbox: crash-0412.txt. Find the cause." Claude reads the code and names the cause. Then a second Claude session sends "run the tests" to the first one. The first session shows it as "from: session B" and runs the tests.

![recording](recording.svg)

## What to look at

- The cyan line above the prompt reads `DROP BOX: watching inbox/ every 2 s (0 files seen)`. The mod draws it.
- A file is copied into `inbox/` from a hidden shell. The prompt box stays empty.
- The transcript shows `Prompt from the drop-box plugin` and the text `A file arrived in inbox: crash-0412.txt. Find the cause.` The mod wrote that turn, not a person.
- Claude finds the cause: `average()` divides by `len(values)`, and an empty batch gives zero.
- The cyan line changes to `crash-0412.txt arrived, turn started (1 files seen)`.
- A second session, started with `DROP_ROLE=B`, runs in a hidden window. It sends `run the tests` to the first session.
- The transcript shows `Another Claude session sent a message:` and the text starts with `[from: session B]`. The mod adds that label. Claude then runs the tests.

## Plain Claude Code vs with this mod

- Plain Claude Code waits for a typed prompt. A file, a timer or another session cannot start a turn. The workaround is a cron job around `claude -p`, which starts a new session each time.
- With the mod, any event can start a turn in the session you already have open, with all its context. When Claude is busy, the new text joins the running turn.
- Plain Claude Code shows a message from another session as it arrived. The mod can rewrite it, label it or drop it before the model reads it.

## Behind the scenes

```mermaid
sequenceDiagram
    participant A as Session A
    participant Mod as The mod hooks
    participant Disk
    participant B as Session B
    participant Model
    A->>Mod: session.start
    Mod->>Disk: write .drop/a.id and list inbox
    Mod->>Mod: $.clock.every 2000 runs scan
    B->>Mod: session.start with DROP_ROLE B
    Mod->>Disk: tellA waits for .drop/a.id
    loop every 2 s
        Mod->>Disk: $.fs.list inbox
    end
    Disk-->>Mod: new file crash-0412.txt
    Mod->>A: $.prompt.submit A file arrived
    A->>Model: turn starts with no typing
    B->>A: $.session.send run the tests
    A->>Mod: session.receive from a peer
    Mod->>A: next with from session B label
    A->>Model: turn runs the tests
```

The mod gives the session two doors besides the keyboard: a timer that watches a folder, and a message from another session. Both end in a turn. The mod never calls the model. It only submits a prompt, or labels a message, and the engine runs the turn.

## How it works

| Piece | Event or `$` call | What it does |
| --- | --- | --- |
| Poll the folder | `$.clock.every(2000, ...)` and `$.fs.list('inbox')` | Every 2 s, look for files not seen before. |
| Start the turn | `$.prompt.submit({ text, wait: false })` | Submits the prompt with no typing. It starts a turn when idle and joins the running turn when busy. |
| Remember files | `atom`, `read`, `update` over `$.state` | Keeps the list of seen files and the band text. They survive a hot reload. |
| Publish the session id | `session.start`, `$.session.id()`, `$.fs.write` | Session A writes its id to `.drop/a.id`. |
| Send to another session | `$.session.send({ to: { sessionId }, text })` | Session B (`DROP_ROLE=B`, read with `$.env.get`) sends one message to A. |
| Label the message | `on('session.receive', ...)` | Checks `e.origin.kind === 'peer'` and passes on `[from: session B] ...`. |
| Draw the band | `ui.render` with `component: 'AbovePrompt'` | Shows what the box is doing. |

Key lines from `mod/hooks/register.tsx`:

```ts
$.clock.every(2000, () => scan($))
void $.prompt.submit({ text: `A file arrived in inbox: ${name}. Find the cause.`, wait: false })
await $.session.send({ to: { sessionId }, text: 'run the tests' })
return next({ ...e, text: `[from: session B] ${e.text}` })
```

`scan` and `tellA` take `$`, so they are top-level functions, as the API requires.

Session to session works. Two sessions on the same machine reach each other by session id. The receiver sees `origin.kind` as `peer`. In the recording, session B runs in a hidden tmux window, so only session A is on screen.

## Try it

```
claude --plugin-dir ./04-turns-from-outside/mod
```

In another terminal, in the same folder, copy a file into `inbox/`:

```
cp staged/crash-0412.txt inbox/
```

The `seed/` folder holds the demo project: `app.py`, `test_app.py` and `staged/crash-0412.txt`. To try the session message, start a second session in the same folder with `DROP_ROLE=B claude --plugin-dir "$(cat .drop/mod-path)"`.

Recorded on Claude Code 2.1.336.
