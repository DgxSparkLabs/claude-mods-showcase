# 19 The model, called by the mod: "Side question, off the record"

[← 18 Memory and timers](../18-memory-timers/) · [All demos](../README.md#demos) · [20 Subagents →](../20-subagents/)

One-off completions, streams, session forks and classifiers.

## What you will see

You ask the model to add input validation to `cli.py`. It edits the file. Then you type `/aside why did you validate it that way?`. A pane opens beside the chat. It shows your question, a short answer, and a line such as "fork read 35226 tokens from the cache, 51 new". The chat itself gets no new question and no answer: the command row stays empty. A line above the prompt says how a small model sorted your last prompt (`change`) and how many asides were kept out of the chat. You close the pane with Esc and ask for a test. The band changes with each prompt, and the model works on the test as if the aside never happened.

![recording](recording.svg)

## What to look at

- The pane: question, answer and the cache line. The answer knows what the model just did, because the fork reads the whole session so far.
- The cache line. Most of the tokens come from the prompt cache, so the side question costs little.
- The row under `/aside ...` in the chat: it holds only the word `aside:` and no text. The answer is not in the transcript.
- The band row `aside: prompt is a change (haiku) | 1 aside, not in chat`. Each prompt is sorted into `question` or `change` by a separate call to Haiku.
- The last turn (the test): the model never mentions the aside.

## Plain Claude Code vs with this mod

- Plain: anything you ask lands in the main conversation. The model reads it, and it stays in the context and the transcript. A hook can run a shell command, but it has no way to ask the session's own model a question.
- With the mod: the mod calls the model itself. [`$.model.fork`](../docs/DOLLAR_REFERENCE.md#ref-dollar-model-fork) asks over the session's own history and shares its prompt cache. [`$.model.classify`](../docs/DOLLAR_REFERENCE.md#ref-dollar-model-classify) asks a cheap model to label text. The mod decides what is shown and what the main thread sees.

## Behind the scenes

How to read this: time runs top to bottom. Each coloured column is one actor. Arrows are messages; the step numbers match the list below.

```mermaid
sequenceDiagram
    box rgba(233, 30, 99, 0.18) 👤 You
      participant You as 👤 You
    end
    box rgba(33, 150, 243, 0.18) 🖥️ Claude Code
      participant CC as 🖥️ Claude Code
    end
    box rgba(255, 152, 0, 0.18) 🔌 The mod
      participant Mod as 🔌 The mod
    end
    box rgba(156, 39, 176, 0.18) 🧠 Small model
      participant Haiku as 🧠 Small model
    end
    box rgba(156, 39, 176, 0.18) 🧠 Fork of the session
      participant Fork as 🧠 Fork of the session
    end
    box rgba(0, 188, 212, 0.18) 🖼️ Screen
      participant Screen as 🖼️ Screen
    end
    You->>CC: 1. you ask for input validation in cli.py
    CC->>Mod: 2. the prompt is about to be sent - prompt.submit
    Mod->>Haiku: 3. the mod asks a small model to label it question or change - $.model.classify
    Haiku-->>Mod: 4. the label is change
    Mod-->>CC: 5. the mod lets the prompt go on unchanged - next
    CC->>CC: 6. Claude Code runs a normal turn and edits the file
    Mod-->>Screen: 7. the band above the prompt shows the label - ui.render
    You->>CC: 8. you type /aside and a side question
    CC->>Mod: 9. Claude Code passes the command to the mod - command.run
    Mod->>Screen: 10. the mod opens a pane - $.ui.open
    Mod->>Fork: 11. the mod asks a copy of the session the question - $.model.fork
    Fork-->>Mod: 12. the answer comes back with a count of cached tokens
    Mod-->>CC: 13. the mod returns empty text, so the chat gets nothing - command.run
    Mod-->>Screen: 14. the pane shows question, answer and cache line - ui.render
```

<details>
<summary>Step by step</summary>

1. You give the model a normal coding task. [`prompt`](../docs/DOLLAR_REFERENCE.md#event-group-prompt)
2. Claude Code lets the mod see the prompt before the model does. [`prompt.submit`](../docs/DOLLAR_REFERENCE.md#event-group-prompt)
3. The mod asks a cheap, fast model to sort the prompt into question or change. [`$.model.classify`](../docs/DOLLAR_REFERENCE.md#noun-model)
4. The small model answers with one word. [`classify`](../docs/DOLLAR_REFERENCE.md#noun-model)
5. The mod passes the prompt on untouched. If the label call fails, it also does this. [`next`](../docs/DOLLAR_REFERENCE.md#event-group-prompt)
6. The main model does the work as usual and edits the file. [`turn`](../docs/DOLLAR_REFERENCE.md#event-group-turn)
7. The mod draws the label in the band above the prompt, with the number of asides. [`ui.render`](../docs/DOLLAR_REFERENCE.md#event-group-ui)
8. You type the mod's own command with a side question, such as why it validated that way. `/aside`
9. Claude Code hands the typed command to the mod. [`command.run`](../docs/DOLLAR_REFERENCE.md#event-group-command)
10. The mod opens a pane beside the chat for the answer. [`$.ui.open`](../docs/DOLLAR_REFERENCE.md#noun-ui)
11. The mod asks a fork. A fork reads the whole session so far, and shares its prompt cache, so it costs little. [`$.model.fork`](../docs/DOLLAR_REFERENCE.md#noun-model)
12. The fork sends back its answer and how many tokens came from the cache. [`usage`](../docs/DOLLAR_REFERENCE.md#noun-model)
13. The mod answers the command with empty text. The question and answer never enter the transcript. [`command.run`](../docs/DOLLAR_REFERENCE.md#event-group-command)
14. The pane draws the question, the answer and the cache line. Esc closes it. [`Pane`](../docs/DOLLAR_REFERENCE.md#render-site-pane)

</details>

`/aside` is the command this mod adds. It asks the session a side question that the chat never sees. The band row `aside: prompt is a ...` tells you how the small model sorted your last prompt.

The mod sits next to the conversation, not in it. It makes two calls to a model of its own. One is a cheap label on every prompt. The other is a fork that reads the cached session. Neither result goes back to the main thread. Both go to the screen only.

## How it works

- Event [`session.start`](../docs/DOLLAR_REFERENCE.md#ref-session-start) and [`$.command.register`](../docs/DOLLAR_REFERENCE.md#ref-dollar-command-register): add `/aside`.
- Event [`command.run`](../docs/DOLLAR_REFERENCE.md#ref-command-run) (matcher `{ command: 'aside' }`): reads `e.args`, opens a pane with [`$.ui.open`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-open), calls [`$.model.fork({ prompt, effort: 'low' })`](../docs/DOLLAR_REFERENCE.md#ref-dollar-model-fork) and stores the answer and `usage.cache_read_input_tokens` in plugin state. It answers `{ text: '' }`, so the model gets no text from the command.
- Event [`prompt.submit`](../docs/DOLLAR_REFERENCE.md#ref-prompt-submit): calls `$.model.classify(e.text, ['question', 'change'], { model: 'haiku' })`, the cheapest model the call allows, and stores the label. A failure leaves the prompt untouched.
- Event [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) for [`AbovePrompt`](../docs/DOLLAR_REFERENCE.md#ref-aboveprompt) draws the band row; for [`Pane`](../docs/DOLLAR_REFERENCE.md#ref-pane) it draws the answer.
- Not used: [`$.model.complete`](../docs/DOLLAR_REFERENCE.md#ref-dollar-model-complete) and [`$.model.stream`](../docs/DOLLAR_REFERENCE.md#ref-dollar-model-stream). A fork cannot stream, so the answer appears at once when it is ready.

Key lines in `mod/hooks/register.tsx`:

```tsx
const r = await $.model.fork({ prompt: `Side question ... ${q}`, effort: 'low' })
const k = await $.model.classify(e.text, ['question', 'change'], { model: 'haiku' })
```

`ask` takes `$`. The API needs such a helper at the top level of the module, outside the hooks.

## Try it

```
claude --plugin-dir ./19-model-calls/mod
```

Give the model any coding task, then type `/aside` and a question about it. Esc closes the pane. The calls are billed to your session.

## Recorded on

Claude Code 2.1.336, model Haiku, terminal 110x44. To record again: `python3 runner/record.py 19-model-calls --rows 44`.

## Interfaces used

Generated by `python3 tools/crosslink.py`. Each item: its full entry in the `$` reference, then the line in this demo that uses it.

- [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) · [`mod/hooks/register.tsx` line 37](mod/hooks/register.tsx#L37)
- [`prompt.submit`](../docs/DOLLAR_REFERENCE.md#ref-prompt-submit) · [`mod/hooks/register.tsx` line 42](mod/hooks/register.tsx#L42)
- [`command.run`](../docs/DOLLAR_REFERENCE.md#ref-command-run) · [`mod/hooks/register.tsx` line 29](mod/hooks/register.tsx#L29)
- [`session.start`](../docs/DOLLAR_REFERENCE.md#ref-session-start) · [`mod/hooks/register.tsx` line 23](mod/hooks/register.tsx#L23)
- [`$.ui.invalidate`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-invalidate) · [`mod/hooks/register.tsx` line 37](mod/hooks/register.tsx#L37)
- [`$.ui.resolve`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-resolve) · [`mod/hooks/register.tsx` line 57](mod/hooks/register.tsx#L57)
- [`$.ui.open`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-open) · [`mod/hooks/register.tsx` line 32](mod/hooks/register.tsx#L32)
- [`$.model.fork`](../docs/DOLLAR_REFERENCE.md#ref-dollar-model-fork) · [`mod/hooks/register.tsx` line 13](mod/hooks/register.tsx#L13)
- [`$.model.classify`](../docs/DOLLAR_REFERENCE.md#ref-dollar-model-classify) · [`mod/hooks/register.tsx` line 45](mod/hooks/register.tsx#L45)
- [`$.command.register`](../docs/DOLLAR_REFERENCE.md#ref-dollar-command-register) · [`mod/hooks/register.tsx` line 24](mod/hooks/register.tsx#L24)
- [`AbovePrompt`](../docs/DOLLAR_REFERENCE.md#ref-aboveprompt) · [`mod/hooks/register.tsx` line 53](mod/hooks/register.tsx#L53)
- [`Pane`](../docs/DOLLAR_REFERENCE.md#ref-pane) · [`mod/hooks/register.tsx` line 67](mod/hooks/register.tsx#L67)
- [`Box`](../docs/DOLLAR_REFERENCE.md#ref-box) · [`mod/hooks/register.tsx` line 73](mod/hooks/register.tsx#L73)
- [`Text`](../docs/DOLLAR_REFERENCE.md#ref-text) · [`mod/hooks/register.tsx` line 60](mod/hooks/register.tsx#L60)

[← 18 Memory and timers](../18-memory-timers/) · [All demos](../README.md#demos) · [20 Subagents →](../20-subagents/)
