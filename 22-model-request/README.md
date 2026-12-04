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
    box rgb(237, 231, 246) 🧠 Model
      participant Model as 🧠 Model
    end
    box rgb(232, 245, 233) 🛠️ Tools
      participant Tool as 🛠️ Tools
    end
    You->>CC: 1. you type a prompt
    CC->>Mod: 2. a turn starts - turn.start
    Mod->>Mod: 3. the mod keeps the prompt text - $.state
    CC->>Mod: 4. Claude Code is about to call the model - turn.step
    alt record mode, or this request is not on the tape
        Mod->>Model: 5. the mod passes the request on - next
        Model-->>Mod: 6. the model streams text, tool calls and a stop
        Mod->>Mod: 7. the mod copies the chunks onto a tape
        Mod-->>CC: 8. the same chunks go on to Claude Code
    else replay mode and the request is on the tape
        Note over Mod: next is never called
        Mod-->>CC: 9. the mod plays the stored answer with 0 tokens - yield
    end
    CC->>Tool: 10. Claude Code runs the tool calls for real
    CC->>Mod: 11. Claude Code asks what to draw above the prompt - ui.render
    Mod-->>You: 12. the band shows one row per request and its tokens
    You->>CC: 13. you type /replay
    CC->>Mod: 14. the mod switches between record and replay - command.run
```

**Step by step**

1. You type a prompt, for example one that writes a file and runs it. [`prompt`](../docs/DOLLAR_REFERENCE.md#event-group-prompt)
2. Claude Code announces a new turn. [`turn.start`](../docs/DOLLAR_REFERENCE.md#event-group-turn)
3. The mod stores the prompt text. It uses the text and the step number as the key for the tape. [`$.state`](../docs/DOLLAR_REFERENCE.md#noun-state)
4. A turn can need several model requests. Each one passes through the mod first. [`turn.step`](../docs/DOLLAR_REFERENCE.md#event-group-turn)
5. In record mode the mod forwards the request to the model. [`next`](../docs/DOLLAR_REFERENCE.md#event-group-turn)
6. The model answers as a stream of small pieces called chunks. [`chunks`](../docs/DOLLAR_REFERENCE.md#event-group-turn)
7. The mod copies the text, tool names and tool arguments into the tape. `tape`
8. It then passes every chunk on, so Claude Code sees no difference. `yield*`
9. In replay mode the mod does not ask the model. It plays the stored chunks, with zero tokens, and fresh tool ids. `yield`
10. The tools still run for real. Only the model is replaced. [`tool`](../docs/DOLLAR_REFERENCE.md#event-group-tool)
11. Claude Code asks the mod to draw the band above the prompt. [`ui.render`](../docs/DOLLAR_REFERENCE.md#event-group-ui)
12. The band shows RECORD or REPLAY, one row per request with its tokens, and a total. [`AbovePrompt`](../docs/DOLLAR_REFERENCE.md#render-site-aboveprompt)
13. You type the mod's own command. `/replay`
14. The mod flips the mode. Claude Code only passes the command on. [`command.run`](../docs/DOLLAR_REFERENCE.md#event-group-command)

`/replay` is the command this mod adds. It switches between recording answers and playing them back. The tape is the mod's list of stored answers. It lives in plugin state and lasts for the session.

The mod sits between Claude Code and the model, on every request of a turn. In record mode it passes the stream through and keeps a copy. In replay mode it answers from the copy and never asks the model. The tools still run for real.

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
