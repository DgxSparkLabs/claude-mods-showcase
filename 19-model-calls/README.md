# 19 The model, called by the mod: "Aside"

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
- With the mod: the mod calls the model itself. `$.model.fork` asks over the session's own history and shares its prompt cache. `$.model.classify` asks a cheap model to label text. The mod decides what is shown and what the main thread sees.

## Behind the scenes

How to read this: time runs top to bottom. Each coloured column is one actor. Arrows are messages; the step numbers match the list below.

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'fontSize': '15px', 'noteBkgColor': '#fff7cc'}}}%%
sequenceDiagram
    box rgb(255, 228, 240) 👤 You
      participant You as 👤 You
    end
    box rgb(227, 242, 253) 🖥️ Claude Code
      participant CC as 🖥️ Claude Code
    end
    box rgb(255, 236, 204) 🔌 The mod
      participant Mod as 🔌 The mod
    end
    box rgb(237, 231, 246) 🧠 Small model
      participant Haiku as 🧠 Small model
    end
    box rgb(237, 231, 246) 🧠 Fork of the session
      participant Fork as 🧠 Fork of the session
    end
    box rgb(224, 247, 250) 🖼️ Screen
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

**Step by step**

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

`/aside` is the command this mod adds. It asks the session a side question that the chat never sees. The band row `aside: prompt is a ...` tells you how the small model sorted your last prompt.

The mod sits next to the conversation, not in it. It makes two calls to a model of its own. One is a cheap label on every prompt. The other is a fork that reads the cached session. Neither result goes back to the main thread. Both go to the screen only.

## How it works

- Event `session.start` and `$.command.register`: add `/aside`.
- Event `command.run` (matcher `{ command: 'aside' }`): reads `e.args`, opens a pane with `$.ui.open`, calls `$.model.fork({ prompt, effort: 'low' })` and stores the answer and `usage.cache_read_input_tokens` in plugin state. It answers `{ text: '' }`, so the model gets no text from the command.
- Event `prompt.submit`: calls `$.model.classify(e.text, ['question', 'change'], { model: 'haiku' })`, the cheapest model the call allows, and stores the label. A failure leaves the prompt untouched.
- Event `ui.render` for `AbovePrompt` draws the band row; for `Pane` it draws the answer.
- Not used: `$.model.complete` and `$.model.stream`. A fork cannot stream, so the answer appears at once when it is ready.

Key lines in `mod/hooks/register.tsx`:

```tsx
const r = await $.model.fork({ prompt: `Side question ... ${q}`, effort: 'low' })
const k = await $.model.classify(e.text, ['question', 'change'], { model: 'haiku' })
```

`ask` is a top-level function, because functions that take `$` must be.

## Try it

```
claude --plugin-dir ./19-model-calls/mod
```

Give the model any coding task, then type `/aside` and a question about it. Esc closes the pane. The calls are billed to your session.

## Recorded on

Claude Code 2.1.336, model haiku, 110x44 terminal, by `python3 runner/record.py 19-model-calls --rows 44`.
