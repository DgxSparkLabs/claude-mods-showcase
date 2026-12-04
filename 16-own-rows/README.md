# 16 Rows of your own in the transcript: "Recap cards"

## What you will see

You ask Claude to add a `--verbose` flag to `cli.py`. It edits the file and answers. Right after the answer, a framed card appears in the transcript: "Recap 1", a one-line recap, and `files changed: cli.py`. You ask it to document the flag in `README.md`. A second card, "Recap 2", follows with `files changed: README.md`. Then you type `/clear`. The screen empties. You type `/resume` and pick the same session. The two cards come back, in place.

![recording](recording.svg)

## What to look at

- The cyan frames under each answer. The engine did not draw them. The mod did.
- The line `files changed: ...`. The mod collected it from the `Edit` calls of that turn.
- The end of the recording: after `/clear` and `/resume`, `Recap 1` and `Recap 2` are in the transcript again.

## Plain Claude Code vs with this mod

- Plain: every row in the transcript comes from the engine (your prompts, answers, tool calls, notices). A plugin can print a dim line with `$.ui.log`, but that line is not a kept row and is gone after a resume.
- With the mod: the mod appends a row with its own name (`recap.card`) and its own data. The transcript file keeps it, the mod draws it as it likes, and a resume brings it back. The model does not read the row, because it is a notice.

## Behind the scenes

```mermaid
sequenceDiagram
    actor You
    participant CC as Claude Code
    participant Mod as The mod hooks
    participant Model
    participant Disk as Transcript
    You->>CC: prompt
    CC->>Mod: prompt.submit
    Mod->>Mod: clear the files list
    CC->>Model: request
    loop each Edit or Write
        CC->>Mod: tool.call
        Mod->>CC: next e runs the tool
        Mod->>Mod: remember the file name
    end
    Model-->>CC: answer
    CC->>Mod: turn.complete
    Mod->>Model: $.model.complete haiku recap
    Model-->>Mod: 12 word recap
    Mod->>CC: $.session.messages count cards
    Mod->>Disk: $.session.append recap.card row
    CC->>Mod: ui.render plugin recap card
    Mod-->>You: framed card with recap and files
    Note over Disk: after /clear and /resume the row is drawn again
```

The mod adds its own row to the conversation. After the turn it asks a cheap model for a recap and appends a named system row. The row is stored in the transcript, so it comes back on `/resume`, and the engine asks the mod to draw it each time. The main model never reads it.

## How it works

- Event `tool.call` for `Edit` and `Write`: remember the file name of each change in this turn.
- Event `turn.complete`: ask `$.model.complete({ model: 'haiku', ... })` for a recap of at most 12 words, then call `$.session.append` with `type: 'system'`, `name: 'recap.card'` and `data: { n, line, files }`.
- Event `ui.render` with matcher `{ plugin: 'recap', component: 'card' }`: the engine raises it for each named row, with `props.text` and `props.data`. The hook draws the frame.
- Call `$.session.messages({ name: 'recap.card' })`: counts the cards so far, for the number.

Key lines in `mod/hooks/register.tsx`:

```tsx
await $.session.append({
  message: { type: 'system', name: 'recap.card', content: [{ type: 'text', text: line }], data: { n, line, files: touched } },
})
```

`recapLine` is a top-level function, because functions that take `$` must be.

Two things differ from the plan:

- The plan said to use `$.ui.place` and state with `lasts: "transcript"`. The docs say `$.ui.place` rows are display only and `--resume` brings none back. A named row from `$.session.append` is stored in the transcript, so the demo uses that, and needs no plugin state.
- The plan said the driver quits and runs `claude --resume`. The recorder runs one session, so the demo uses `/clear` and then `/resume` inside it.

## Try it

```
claude --plugin-dir ./16-own-rows/mod
```

Ask Claude to edit a file. A card follows each answer. Run `/clear`, then `/resume`, and pick the session to see the cards return.

## Recorded on

Claude Code 2.1.336, model haiku, 110x44 terminal, by `python3 runner/record.py 16-own-rows --rows 44`.
