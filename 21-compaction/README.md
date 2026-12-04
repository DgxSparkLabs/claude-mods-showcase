# 21 Compaction and the conversation: "Pin it, compact, still verbatim"

[← 20 Subagents](../20-subagents/) · [All demos](../README.md#demos) · [22 The model request itself →](../22-model-request/)

Decide what a compaction keeps; compact, resume or branch from code.

## What you will see

You ask for a 5-step deploy checklist and get it. You type `/pin`. A toast says "Pinned (288 characters)" and a line confirms the last answer is pinned. Two filler questions follow (three colors, three fruits). Then you type `/compact`. A row appears with the text "Pinned answer 1, kept word for word:" and the full checklist under it. After the compaction you ask "Repeat the deploy checklist word for word." and the model prints the five steps exactly as first written.

![recording](recording.svg)

## What to look at

- The toast and the reply after `/pin`: the mod read the newest answer from the conversation and stored it.
- The row "Pinned answer 1, kept word for word:" at the compaction. It holds the checklist whole.
- The toast "Compaction kept 1 pinned answer".
- The last answer: the same five steps, word for word.

## Plain Claude Code vs with this mod

- Plain: `/compact` writes one summary. You can type instructions after `/compact`, but you cannot mark one earlier answer and make the engine keep that exact text.
- With the mod: you pick what survives (`/pin`), and a hook on the compaction adds those answers to what is kept, unchanged.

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
    box rgba(156, 39, 176, 0.18) 🧠 Summarizer
      participant Model as 🧠 Summarizer
    end
    Mod->>CC: 1. the session opens and the mod adds the /pin command - $.command.register
    You->>CC: 2. you type /pin
    CC->>Mod: 3. Claude Code passes the command to the mod - command.run
    Mod->>CC: 4. the mod reads the conversation so far - $.session.messages
    Mod->>Mod: 5. it keeps the newest answer in plugin state
    Mod-->>You: 6. a toast says Pinned - $.ui.toast
    You->>CC: 7. you type /compact
    CC->>Mod: 8. Claude Code asks the mod before it compacts - session.compact
    alt nothing is pinned
        Mod->>CC: 9. the mod changes nothing - next
    else something is pinned
        Mod->>CC: 10. the mod adds a rule - do not retell the pinned answers - instructions
        CC->>Model: 11. the summarizer writes the summary with that rule
        Model-->>CC: 12. the summary comes back
        Mod->>CC: 13. the mod appends the pinned text to the new message list - messages
        Mod-->>You: 14. a toast says the pinned answer was kept - $.ui.toast
    end
```

<details>
<summary>Step by step</summary>

1. When the session opens, the mod adds a slash command named `/pin`. [`$.command.register`](../docs/DOLLAR_REFERENCE.md#noun-command)
2. You type `/pin` after an answer you want to keep. `/pin`
3. Claude Code hands the command to the mod. [`command.run`](../docs/DOLLAR_REFERENCE.md#event-group-command)
4. The mod reads all messages of the session and picks the newest answer from the model. [`$.session.messages`](../docs/DOLLAR_REFERENCE.md#noun-session)
5. The mod stores that text in plugin state, so it is still there at compaction time. [`$.state`](../docs/DOLLAR_REFERENCE.md#noun-state)
6. A toast tells you how many characters were pinned. [`$.ui.toast`](../docs/DOLLAR_REFERENCE.md#noun-ui)
7. You type `/compact`, which squeezes the old conversation into a summary. `/compact`
8. Claude Code asks the mod first. The hook runs only for a typed compaction. [`session.compact`](../docs/DOLLAR_REFERENCE.md#event-group-session)
9. With nothing pinned the mod calls `next` and the compaction runs as usual. [`next`](../docs/DOLLAR_REFERENCE.md#event-group-session)
10. With something pinned the mod adds a rule to the instructions. The summary must say that the pinned answers stay in full. [`instructions`](../docs/DOLLAR_REFERENCE.md#event-group-session)
11. The summarizer model writes the summary. The mod does not summarize anything itself. [`summary`](../docs/DOLLAR_REFERENCE.md#event-group-session)
12. The summary comes back to Claude Code. [`out`](../docs/DOLLAR_REFERENCE.md#event-group-session)
13. The mod adds the pinned text, word for word, to the new message list. It cannot be shortened this way. [`messages`](../docs/DOLLAR_REFERENCE.md#event-group-session)
14. A toast says the compaction kept the pinned answer. [`$.ui.toast`](../docs/DOLLAR_REFERENCE.md#noun-ui)

</details>

`/pin` is the command this mod adds. It marks the newest answer to keep whole through a compaction. The pinned text lives in plugin state until the compaction asks for it.

The mod does not summarize anything. It tells the summarizer, through `instructions`, not to retell the pinned answers. Then it adds the pinned text to the new message list itself, so the words survive exactly. The pin is plugin state, read again at compaction time.

## How it works

- Event [`session.start`](../docs/DOLLAR_REFERENCE.md#ref-session-start) and call [`$.command.register`](../docs/DOLLAR_REFERENCE.md#ref-dollar-command-register): add `/pin`.
- Event [`command.run`](../docs/DOLLAR_REFERENCE.md#ref-command-run): read the newest assistant message with [`$.session.messages()`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-messages), store it in plugin state (`atom`, `update`) and show [`$.ui.toast`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-toast).
- Event [`session.compact`](../docs/DOLLAR_REFERENCE.md#ref-session-compact) with matcher `{ trigger: 'manual' }`: runs for the `/compact` you type. It adds a rule to `instructions`, calls `next(e)`, and appends a message with the pinned text to `out.messages`.

Key lines in `mod/hooks/register.tsx`:

```tsx
const out = await next({ ...e, instructions: e.instructions ? `${e.instructions}\n${rule}` : rule })
if (out.skip) return out
return { ...out, messages: [...out.messages, { role: 'user', text: kept, toolUses: [] }] }
```

`lastAnswer` takes `$`. The API needs such a helper at the top level of the module, outside the hooks.

A mod's own [`$.session.compact({ instructions })`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-compact) does not raise its own [`session.compact`](../docs/DOLLAR_REFERENCE.md#ref-session-compact) hook. It also runs only between turns. A typed `/compact` does raise the hook, with trigger `manual`. So this demo uses the typed `/compact`.

## Try it

```
claude --plugin-dir ./21-compaction/mod
```

Ask for something, type `/pin`, chat a little, type `/compact`, then ask for the pinned text.

## Limits

- a summary often keeps a short list well, and we did not run a plain compaction to compare. Pinning matters most for long or exact text that a summary would shorten.

## Recorded on

Claude Code 2.1.336, model Haiku, terminal 110x44. To record again: `python3 runner/record.py 21-compaction --rows 44`.

## Interfaces used

Generated by `python3 tools/crosslink.py`. Each item: its full entry in the `$` reference, then the line in this demo that uses it.

- [`command.run`](../docs/DOLLAR_REFERENCE.md#ref-command-run) · [`mod/hooks/register.tsx` line 19](mod/hooks/register.tsx#L19)
- [`session.start`](../docs/DOLLAR_REFERENCE.md#ref-session-start) · [`mod/hooks/register.tsx` line 14](mod/hooks/register.tsx#L14)
- [`session.compact`](../docs/DOLLAR_REFERENCE.md#ref-session-compact) · [`mod/hooks/register.tsx` line 28](mod/hooks/register.tsx#L28)
- [`$.ui.toast`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-toast) · [`mod/hooks/register.tsx` line 23](mod/hooks/register.tsx#L23)
- [`$.session.messages`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-messages) · [`mod/hooks/register.tsx` line 8](mod/hooks/register.tsx#L8)
- [`$.command.register`](../docs/DOLLAR_REFERENCE.md#ref-dollar-command-register) · [`mod/hooks/register.tsx` line 15](mod/hooks/register.tsx#L15)

[← 20 Subagents](../20-subagents/) · [All demos](../README.md#demos) · [22 The model request itself →](../22-model-request/)
