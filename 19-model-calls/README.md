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

```mermaid
sequenceDiagram
    actor You
    participant CC as Claude Code
    participant Mod as The mod (hooks)
    participant Haiku as Small model
    participant Fork as Fork of the session
    You->>CC: add validation to cli.py
    CC->>Mod: prompt.submit
    Mod->>Haiku: $.model.classify question or change
    Haiku-->>Mod: change
    Mod-->>CC: next(e) prompt unchanged
    CC->>CC: normal turn, edits cli.py
    CC->>Mod: ui.render AbovePrompt
    Mod-->>You: band shows the label
    You->>CC: /aside why did you validate it
    CC->>Mod: command.run aside
    Mod->>CC: $.ui.open pane
    Mod->>Fork: $.model.fork effort low
    Fork-->>Mod: answer + cache_read tokens
    Mod-->>CC: text empty, chat gets nothing
    CC->>Mod: ui.render Pane
    Mod-->>You: question, answer, cache line
```

The mod sits next to the conversation, not in it. Two of its own calls go to a model: a cheap classifier on every prompt, and a fork that reads the session's cached history. Neither result is returned to the main thread; both go to the screen only.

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
