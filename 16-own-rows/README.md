# 16 Rows of your own: "Cards that survive a resume"

[← 15 Pixels in a terminal](../15-pixels/) · [All demos](../README.md#demos) · [17 Rewrite what is stored →](../17-rewrite-stored/)

Named transcript rows that the model can read and that survive resume.

## What you will see

You ask Claude to add a `--verbose` flag to `cli.py`. It edits the file and answers. Right after the answer, a framed card appears in the transcript: "Recap 1", a one-line recap, and `files changed: cli.py`. You ask it to document the flag in `README.md`. A second card, "Recap 2", follows with `files changed: README.md`. Then you type `/clear`. The screen empties. You type `/resume` and pick the same session. The two cards come back, in place.

![recording](recording.svg)

## What to look at

- The cyan frames under each answer. The engine did not draw them. The mod did.
- The line `files changed: ...`. The mod collected it from the `Edit` calls of that turn.
- The end of the recording: after `/clear` and `/resume`, `Recap 1` and `Recap 2` are in the transcript again.

## Plain Claude Code vs with this mod

- Plain: every row in the transcript comes from the engine (your prompts, answers, tool calls, notices). A plugin can print a dim line with [`$.ui.log`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-log), but that line is not a kept row and is gone after a resume.
- With the mod: the mod appends a row with its own name (`recap.card`) and its own data. The transcript file keeps it, the mod draws it as it likes, and a resume brings it back. The model does not read the row, because it is a notice.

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
    box rgba(156, 39, 176, 0.18) Models
        participant Model as 🧠 Model
        participant Haiku as 🧠 Small model
    end
    box rgba(76, 175, 80, 0.18) Stored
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

<details>
<summary>Step by step</summary>

1. You send a prompt.
2. Claude Code tells the mod. The mod empties its list of changed files. [`prompt.submit`](../docs/DOLLAR_REFERENCE.md#ref-prompt-submit) ([reference](../docs/DOLLAR_REFERENCE.md#event-group-prompt))
3. Claude Code sends the request to the model, as normal.
4. The model edits files and writes its answer.
5. Each time the model edits or writes a file, the mod notes the file name and lets the tool run. [`tool.call`](../docs/DOLLAR_REFERENCE.md#ref-tool-call) ([reference](../docs/DOLLAR_REFERENCE.md#event-group-tool))
6. The turn ends. [`turn.complete`](../docs/DOLLAR_REFERENCE.md#ref-turn-complete) ([reference](../docs/DOLLAR_REFERENCE.md#event-group-turn))
7. The mod asks a small, cheap model to sum up the answer in at most 12 words. [`$.model.complete`](../docs/DOLLAR_REFERENCE.md#ref-dollar-model-complete) ([reference](../docs/DOLLAR_REFERENCE.md#noun-model))
8. The small model returns the recap line.
9. The mod counts the earlier cards, to number the new one. [`$.session.messages`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-messages) ([reference](../docs/DOLLAR_REFERENCE.md#noun-session))
10. The mod adds a row to the conversation, named `recap.card`. The row is stored in the transcript file. [`$.session.append`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-append) ([reference](../docs/DOLLAR_REFERENCE.md#noun-session))
11. Claude Code asks the mod how to draw that named row. [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) ([reference](../docs/DOLLAR_REFERENCE.md#event-group-ui))
12. The mod draws a framed card: "Recap 1", the line, and the files changed.

</details>

What the mod creates: the `recap.card` row, a card in the conversation. The main model never reads it.

The mod adds its own row to the conversation. After the turn it asks a cheap model for a recap and stores it as a named row. Because the row is in the transcript, it comes back on `/resume`, and Claude Code asks the mod to draw it each time.

## How it works

- Event [`tool.call`](../docs/DOLLAR_REFERENCE.md#ref-tool-call) for `Edit` and `Write`: remember the file name of each change in this turn.
- Event [`turn.complete`](../docs/DOLLAR_REFERENCE.md#ref-turn-complete): ask [`$.model.complete({ model: 'haiku', ... })`](../docs/DOLLAR_REFERENCE.md#ref-dollar-model-complete) for a recap of at most 12 words, then call [`$.session.append`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-append) with `type: 'system'`, `name: 'recap.card'` and `data: { n, line, files }`.
- Event [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) with matcher `{ plugin: 'recap', component: 'card' }`: the engine raises it for each named row, with `props.text` and `props.data`. The hook draws the frame.
- Call [`$.session.messages({ name: 'recap.card' })`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-messages): counts the cards so far, for the number.

Key lines in `mod/hooks/register.tsx`:

```tsx
await $.session.append({
  message: { type: 'system', name: 'recap.card', content: [{ type: 'text', text: line }], data: { n, line, files: touched } },
})
```

`recapLine` takes `$`. The API needs such a helper at the top level of the module, outside the hooks.

## Try it

```
claude --plugin-dir ./16-own-rows/mod
```

Ask Claude to edit a file. A card follows each answer. Run `/clear`, then `/resume`, and pick the session to see the cards return.

## Limits

- [`$.ui.place`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-place) rows are display only, and `--resume` brings none back. So the demo uses a named row from [`$.session.append`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-append). It is stored in the transcript and needs no plugin state.
- The recorder runs one session, so the demo uses `/clear` and then `/resume` inside it, not a quit and `claude --resume`.

## Recorded on

Claude Code 2.1.336, model Haiku, terminal 110x44. To record again: `python3 runner/record.py 16-own-rows --rows 44`.

## Interfaces used

Generated by `python3 tools/crosslink.py`. Each item: its full entry in the `$` reference, then the line in this demo that uses it.

- [`tool.call`](../docs/DOLLAR_REFERENCE.md#ref-tool-call) · [`mod/hooks/register.tsx` line 24](mod/hooks/register.tsx#L24)
- [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) · [`mod/hooks/register.tsx` line 47](mod/hooks/register.tsx#L47)
- [`prompt.submit`](../docs/DOLLAR_REFERENCE.md#ref-prompt-submit) · [`mod/hooks/register.tsx` line 17](mod/hooks/register.tsx#L17)
- [`turn.complete`](../docs/DOLLAR_REFERENCE.md#ref-turn-complete) · [`mod/hooks/register.tsx` line 33](mod/hooks/register.tsx#L33)
- [`$.ui.resolve`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-resolve) · [`mod/hooks/register.tsx` line 48](mod/hooks/register.tsx#L48)
- [`$.model.complete`](../docs/DOLLAR_REFERENCE.md#ref-dollar-model-complete) · [`mod/hooks/register.tsx` line 9](mod/hooks/register.tsx#L9)
- [`$.session.messages`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-messages) · [`mod/hooks/register.tsx` line 36](mod/hooks/register.tsx#L36)
- [`$.session.append`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-append) · [`mod/hooks/register.tsx` line 38](mod/hooks/register.tsx#L38)
- [`Box`](../docs/DOLLAR_REFERENCE.md#ref-box) · [`mod/hooks/register.tsx` line 52](mod/hooks/register.tsx#L52)
- [`Text`](../docs/DOLLAR_REFERENCE.md#ref-text) · [`mod/hooks/register.tsx` line 53](mod/hooks/register.tsx#L53)

[← 15 Pixels in a terminal](../15-pixels/) · [All demos](../README.md#demos) · [17 Rewrite what is stored →](../17-rewrite-stored/)
