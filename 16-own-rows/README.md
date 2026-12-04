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

How to read this: time runs top to bottom. Each coloured column is one actor. Arrows are messages; the step numbers match the list below.

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'fontSize': '15px', 'noteBkgColor': '#fff7cc'}}}%%
sequenceDiagram
    box rgb(255, 228, 240) You
        participant You as 👤 You
    end
    box rgb(227, 242, 253) Claude Code
        participant CC as 🖥️ Claude Code
    end
    box rgb(255, 236, 204) The mod
        participant Mod as 🔌 The mod
    end
    box rgb(237, 231, 246) Models
        participant Model as 🧠 Model
        participant Haiku as 🧠 Small model
    end
    box rgb(232, 245, 233) Stored
        participant Disk as 💾 Transcript
    end
    You->>CC: 1. you send a prompt
    CC->>Mod: 2. the mod sees it - prompt.submit
    Note over Mod: The mod empties its list of changed files
    CC->>Model: 3. Claude Code sends the request
    Model-->>CC: 4. the model edits files and answers
    CC->>Mod: 5. each Edit or Write is seen - tool.call
    Note over Mod: The mod remembers each file name
    CC->>Mod: 6. the turn ends - turn.complete
    Mod->>Haiku: 7. ask for a recap of 12 words - $.model.complete
    Haiku-->>Mod: 8. the recap
    Mod->>CC: 9. count the cards so far - $.session.messages
    Mod->>Disk: 10. save a named row with the recap - $.session.append
    CC->>Mod: 11. the row needs drawing - ui.render
    Mod-->>You: 12. a framed card with the recap and the files
    Note over Disk: After /clear and /resume the row is stored, so it is drawn again
```

**Step by step**

1. You send a prompt.
2. Claude Code tells the mod. The mod empties its list of changed files. `prompt.submit` ([reference](../docs/DOLLAR_REFERENCE.md#event-group-prompt))
3. Claude Code sends the request to the model, as normal.
4. The model edits files and writes its answer.
5. Each time the model edits or writes a file, the mod notes the file name and lets the tool run. `tool.call` ([reference](../docs/DOLLAR_REFERENCE.md#event-group-tool))
6. The turn ends. `turn.complete` ([reference](../docs/DOLLAR_REFERENCE.md#event-group-turn))
7. The mod asks a small, cheap model to sum up the answer in at most 12 words. `$.model.complete` ([reference](../docs/DOLLAR_REFERENCE.md#noun-model))
8. The small model returns the recap line.
9. The mod counts the earlier cards, to number the new one. `$.session.messages` ([reference](../docs/DOLLAR_REFERENCE.md#noun-session))
10. The mod adds a row to the conversation, named `recap.card`. The row is stored in the transcript file. `$.session.append` ([reference](../docs/DOLLAR_REFERENCE.md#noun-session))
11. Claude Code asks the mod how to draw that named row. `ui.render` ([reference](../docs/DOLLAR_REFERENCE.md#event-group-ui))
12. The mod draws a framed card: "Recap 1", the line, and the files changed.

What the mod creates: the `recap.card` row, a card in the conversation. The main model never reads it.

The mod adds its own row to the conversation. After the turn it asks a cheap model for a recap and stores it as a named row. Because the row is in the transcript, it comes back on `/resume`, and Claude Code asks the mod to draw it each time.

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
