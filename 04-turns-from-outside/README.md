# 04 Turns from outside: "Files that start turns"

[← 03 Prompt intake](../03-prompt-intake/) · [All demos](../README.md#demos) · [05 The prompt box →](../05-prompt-box/)

Start a turn from a file, a timer or another session.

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
sequenceDiagram
    box rgba(33, 150, 243, 0.18) Session A
        participant A as 🖥️ Session A
    end
    box rgba(255, 152, 0, 0.18) The mod
        participant M as 🔌 The mod
    end
    box rgba(76, 175, 80, 0.18) Folders inbox and .drop
        participant Di as 💾 Folders inbox and .drop
    end
    box rgba(3, 169, 244, 0.18) Session B
        participant B as 💬 Session B
    end
    box rgba(156, 39, 176, 0.18) Model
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

<details>
<summary>Step by step</summary>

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

</details>

The mod adds one band above the prompt, in cyan, that says what the drop box is doing. The `inbox/` folder is the drop box: any file put there starts a turn. The `.drop/` folder holds the id file and the path of the mod.

The mod gives the session two doors besides the keyboard: a timer that watches a folder, and a message from another session. Both end in a turn in the session you already have open. The mod never calls the model. It only submits a prompt or labels a message, and Claude Code runs the turn.

## How it works

| Piece | Event or `$` call | What it does |
| --- | --- | --- |
| Poll the folder | [`$.clock.every(2000, ...)`](../docs/DOLLAR_REFERENCE.md#ref-dollar-clock-every) and [`$.fs.list('inbox')`](../docs/DOLLAR_REFERENCE.md#ref-dollar-fs-list) | Every 2 s, look for files not seen before. |
| Start the turn | [`$.prompt.submit({ text, wait: false })`](../docs/DOLLAR_REFERENCE.md#ref-dollar-prompt-submit) | Submits the prompt with no typing. It starts a turn when idle and joins the running turn when busy. |
| Remember files | `atom`, `read`, `update` over [`$.state`](../docs/DOLLAR_REFERENCE.md#noun-state) | Keeps the list of seen files and the band text. They survive a hot reload. |
| Publish the session id | [`session.start`](../docs/DOLLAR_REFERENCE.md#ref-session-start), [`$.session.id()`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-id), [`$.fs.write`](../docs/DOLLAR_REFERENCE.md#ref-dollar-fs-write) | Session A writes its id to `.drop/a.id`. |
| Send to another session | [`$.session.send({ to: { sessionId }, text })`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-send) | Session B (`DROP_ROLE=B`, read with [`$.env.get`](../docs/DOLLAR_REFERENCE.md#ref-dollar-env-get)) sends one message to A. |
| Label the message | [`on('session.receive', ...)`](../docs/DOLLAR_REFERENCE.md#ref-session-receive) | Checks `e.origin.kind === 'peer'` and passes on `[from: session B] ...`. |
| Draw the band | [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) with `component: 'AbovePrompt'` | Shows what the box is doing. |

Key lines from `mod/hooks/register.tsx`:

```ts
$.clock.every(2000, () => scan($))
void $.prompt.submit({ text: `A file arrived in inbox: ${name}. Find the cause.`, wait: false })
await $.session.send({ to: { sessionId }, text: 'run the tests' })
return next({ ...e, text: `[from: session B] ${e.text}` })
```

`scan` and `tellA` take `$`. The API needs such helpers at the top level of the module, outside the hooks.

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

## Recorded on

Claude Code 2.1.336, model Haiku, terminal 110x32. To record again: `python3 runner/record.py 04-turns-from-outside`.

## Interfaces used

Generated by `python3 tools/crosslink.py`. Each item: its full entry in the `$` reference, then the line in this demo that uses it.

- [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) · [`mod/hooks/register.tsx` line 55](mod/hooks/register.tsx#L55)
- [`session.start`](../docs/DOLLAR_REFERENCE.md#ref-session-start) · [`mod/hooks/register.tsx` line 33](mod/hooks/register.tsx#L33)
- [`session.receive`](../docs/DOLLAR_REFERENCE.md#ref-session-receive) · [`mod/hooks/register.tsx` line 49](mod/hooks/register.tsx#L49)
- [`$.plugin.root`](../docs/DOLLAR_REFERENCE.md#ref-dollar-plugin-root) · [`mod/hooks/register.tsx` line 40](mod/hooks/register.tsx#L40)
- [`$.ui.resolve`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-resolve) · [`mod/hooks/register.tsx` line 56](mod/hooks/register.tsx#L56)
- [`$.session.id`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-id) · [`mod/hooks/register.tsx` line 39](mod/hooks/register.tsx#L39)
- [`$.session.send`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-send) · [`mod/hooks/register.tsx` line 29](mod/hooks/register.tsx#L29)
- [`$.prompt.submit`](../docs/DOLLAR_REFERENCE.md#ref-dollar-prompt-submit) · [`mod/hooks/register.tsx` line 18](mod/hooks/register.tsx#L18)
- [`$.fs.read`](../docs/DOLLAR_REFERENCE.md#ref-dollar-fs-read) · [`mod/hooks/register.tsx` line 28](mod/hooks/register.tsx#L28)
- [`$.fs.write`](../docs/DOLLAR_REFERENCE.md#ref-dollar-fs-write) · [`mod/hooks/register.tsx` line 39](mod/hooks/register.tsx#L39)
- [`$.fs.list`](../docs/DOLLAR_REFERENCE.md#ref-dollar-fs-list) · [`mod/hooks/register.tsx` line 10](mod/hooks/register.tsx#L10)
- [`$.fs.exists`](../docs/DOLLAR_REFERENCE.md#ref-dollar-fs-exists) · [`mod/hooks/register.tsx` line 25](mod/hooks/register.tsx#L25)
- [`$.clock.sleep`](../docs/DOLLAR_REFERENCE.md#ref-dollar-clock-sleep) · [`mod/hooks/register.tsx` line 26](mod/hooks/register.tsx#L26)
- [`$.clock.every`](../docs/DOLLAR_REFERENCE.md#ref-dollar-clock-every) · [`mod/hooks/register.tsx` line 44](mod/hooks/register.tsx#L44)
- [`$.env.get`](../docs/DOLLAR_REFERENCE.md#ref-dollar-env-get) · [`mod/hooks/register.tsx` line 34](mod/hooks/register.tsx#L34)
- [`AbovePrompt`](../docs/DOLLAR_REFERENCE.md#ref-aboveprompt) · [`mod/hooks/register.tsx` line 55](mod/hooks/register.tsx#L55)
- [`Box`](../docs/DOLLAR_REFERENCE.md#ref-box) · [`mod/hooks/register.tsx` line 60](mod/hooks/register.tsx#L60)
- [`Text`](../docs/DOLLAR_REFERENCE.md#ref-text) · [`mod/hooks/register.tsx` line 61](mod/hooks/register.tsx#L61)

[← 03 Prompt intake](../03-prompt-intake/) · [All demos](../README.md#demos) · [05 The prompt box →](../05-prompt-box/)
