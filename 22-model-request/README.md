# 22 The model request itself: "Record once, replay free"

## What you will see

You ask Claude to create `hello.py` and run it. The band above the prompt shows one row per model request: `request 1  model  Write  in 34000  out 90`, `request 2  model  answer ...`, with a total of tokens. You delete the file with `!rm hello.py`, type `/replay`, and send the same prompt. The band turns green and reads `REPLAY (no model call)`. The file appears again, the command runs again, the same closing sentence is printed, and the band says `from tape` on every row and `replay: 0 tokens`.

![recording](recording.svg)

## What to look at

- The record band: yellow `RECORD`, one row per request, with input and output tokens as the API reported them.
- The toast text of `/replay`: "Replay on. A prompt that is on the tape calls no model."
- The replay band: green rows `from tape`, in and out both 0, and the last line `replay: 0 tokens`.
- The transcript of the second run: the same Write and shell calls ran for real, with no model call behind them.

## Plain Claude Code vs with this mod

- Plain: every request of every turn goes to the model. You can read the cost afterwards, but you cannot see a request as it goes, and you cannot answer it yourself.
- With the mod: a hook stands in the path of each request. It copies the response while it streams (record), or answers with a stored response and never asks the model (replay). A mod change, or a prompt, can be tested again for free against a real past answer.

## Behind the scenes

```mermaid
sequenceDiagram
    actor You
    participant CC as Claude Code
    participant Mod as The mod hooks
    participant Model
    participant Tool
    You->>CC: prompt
    CC->>Mod: turn.start
    Mod->>Mod: store the prompt text
    loop each model request of the turn
        CC->>Mod: turn.step
        alt record mode or not on the tape
            Mod->>Model: next e
            Model-->>Mod: chunks text tool input stop
            Mod->>Mod: copy chunks into the tape
            Mod-->>CC: same chunks
        else replay mode and on the tape
            Note over Mod: next is never called
            Mod-->>CC: own chunks tool input text stop with 0 tokens
        end
        CC->>Tool: run the tool calls
        Mod->>CC: ui.render AbovePrompt band
    end
    You->>Mod: /replay toggles the mode
```

The mod sits between Claude Code and the model, on every request of a turn. In record mode it passes the stream through and keeps a copy. In replay mode it answers from the copy and never asks the model, while the tools still run for real.

## How it works

- Event `turn.start`: stores the prompt text of the turn.
- Event `turn.step` (a streaming event, so the hook is an `async function*`): in record mode it forwards the stream with `yield*`, copies the text, tool names and tool arguments from the chunks, and stores the take under the key `step index | prompt`. In replay mode it does not call `next`: it yields its own `tool`, `input`, `text` and `stop` chunks, with zero usage.
- Calls `atom`, `read`, `update`: the tape lives in plugin state.
- Event `command.run` and call `$.command.register`: `/replay` toggles the mode.
- Event `ui.render` for `AbovePrompt`: draws the band.

Key lines in `mod/hooks/register.tsx`:

```tsx
yield { kind: 'tool', index: i, id, name: t.name }
yield { kind: 'input', index: i, json: t.json }
yield { kind: 'stop', stopReason, usage }
```

Deviation from the plan: the plan said the tape is keyed by a hash of the request. The engine does not hand a hook the request's messages (only `messageCount`), so the key is the turn's prompt plus the step number. Replayed tool calls get a new id, so the transcript stays valid. The replay still runs the tools for real; only the model is replaced. The tape lives in plugin state, so it lasts for the session.

## Try it

```
claude --plugin-dir ./22-model-request/mod
```

Send a prompt, then `/replay`, then the same prompt again. Send another prompt in replay mode: it is not on the tape, so it goes to the model and is taped.

## Recorded on

Claude Code 2.1.336, model haiku, 110x32 terminal, by `python3 runner/record.py 22-model-request`.
