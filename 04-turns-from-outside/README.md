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

How to read this: time runs top to bottom. Each coloured column is one actor. Arrows are messages; the step numbers match the list below.

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'fontSize': '15px', 'noteBkgColor': '#fff7cc'}}}%%
sequenceDiagram
    box rgb(227, 242, 253) Session A
        participant A as 🖥️ Session A
    end
    box rgb(255, 236, 204) The mod
        participant M as 🔌 The mod
    end
    box rgb(232, 245, 233) Folders inbox and .drop
        participant Di as 💾 Folders inbox and .drop
    end
    box rgb(225, 245, 254) Session B
        participant B as 💬 Session B
    end
    box rgb(237, 231, 246) Model
        participant Mo as 🧠 Model
    end
    A->>M: 1. the session opens - session.start
    M->>Di: 2. the mod saves the session id in .drop and notes the old files - $.fs.write
    M->>M: 3. the mod starts a 2 second timer - $.clock.every
    B->>M: 4. session B opens, set to send a message - session.start
    B->>Di: 5. B waits for the id file to appear - $.fs.exists
    loop every 2 seconds
        M->>Di: 6. the mod looks for new files in inbox - $.fs.list
    end
    Di-->>M: 7. a new file crash-0412.txt is there
    M->>A: 8. the mod starts a turn, no typing - $.prompt.submit
    A->>Mo: 9. the model finds the cause
    B->>A: 10. B sends the message run the tests - $.session.send
    A->>M: 11. the mod sees a message from another session - session.receive
    M->>A: 12. the mod adds a from session B label - next
    A->>Mo: 13. the model runs the tests
    Note over M: nobody typed anything in session A
```

**Step by step**

1. Session A is the one on screen. When it opens, the mod's start hook runs. [`session.start`](../docs/DOLLAR_REFERENCE.md#event-group-session)
2. The mod writes the session's id to `.drop/a.id` so another session can find it. It also lists `inbox/` once, so old files do not count. [`$.fs.write`](../docs/DOLLAR_REFERENCE.md#noun-fs)
3. The mod starts a timer that fires every 2 seconds. [`$.clock.every`](../docs/DOLLAR_REFERENCE.md#noun-clock)
4. Session B is a second Claude Code, started with `DROP_ROLE=B`. The mod sees that and takes a different path. [`$.env.get`](../docs/DOLLAR_REFERENCE.md#noun-env)
5. B waits up to 30 seconds for the id file to exist. [`$.fs.exists`](../docs/DOLLAR_REFERENCE.md#noun-fs)
6. Every 2 seconds the mod lists the files in `inbox/` and looks for names it has not seen. [`$.fs.list`](../docs/DOLLAR_REFERENCE.md#noun-fs)
7. A new file, `crash-0412.txt`, appears in the folder.
8. The mod submits a prompt by itself: "A file arrived in inbox: crash-0412.txt. Find the cause." It starts a turn when idle, and joins the turn when busy. [`$.prompt.submit`](../docs/DOLLAR_REFERENCE.md#noun-prompt)
9. The model reads the code and names the cause.
10. Session B reads the id and sends session A one message, "run the tests". [`$.session.send`](../docs/DOLLAR_REFERENCE.md#noun-session)
11. Session A's mod sees the message arrive, and sees that it came from another session. [`session.receive`](../docs/DOLLAR_REFERENCE.md#event-group-session)
12. The mod puts `[from: session B]` in front of the text and passes it on. [`next`](../docs/DOLLAR_REFERENCE.md#how-to-read-this)
13. The model runs the tests.

The mod adds one band above the prompt, in cyan, that says what the drop box is doing. The `inbox/` folder is the drop box: any file put there starts a turn. The `.drop/` folder holds the id file and the path of the mod.

The mod gives the session two doors besides the keyboard: a timer that watches a folder, and a message from another session. Both end in a turn in the session you already have open. The mod never calls the model. It only submits a prompt or labels a message, and Claude Code runs the turn.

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
