# 21 Compaction and the conversation: "Pin what survives"

## What you will see

You ask for a 5-step deploy checklist and get it. You type `/pin`: a toast says "Pinned (288 characters)" and a line confirms the last answer is pinned. Two filler questions follow (three colors, three fruits). Then you type `/compact`. A row appears with the text "Pinned answer 1, kept word for word:" and the full checklist under it. After the compaction you ask "Repeat the deploy checklist word for word." and the model prints the five steps exactly as first written.

![recording](recording.svg)

## What to look at

- The toast and the reply after `/pin`: the mod read the newest answer from the conversation and stored it.
- The row "Pinned answer 1, kept word for word:" at the compaction. It holds the checklist whole.
- The toast "Compaction kept 1 pinned answer".
- The last answer: the same five steps, word for word.

## Plain Claude Code vs with this mod

- Plain: `/compact` writes one summary. You can type instructions after `/compact`, but you cannot mark one earlier answer and make the engine keep that exact text.
- With the mod: you pick what survives (`/pin`), and a hook on the compaction adds those answers to what is kept, unchanged.
- Limit: a summary often keeps a short list well, and we did not run a plain compaction to compare. Pinning matters most for long or exact text that a summary would shorten.

## Behind the scenes

```mermaid
sequenceDiagram
    actor You
    participant CC as Claude Code
    participant Mod as The mod hooks
    participant Model as Summarizer
    Note over Mod: session.start
    Mod->>CC: $.command.register /pin
    You->>CC: /pin
    CC->>Mod: command.run pin
    Mod->>CC: $.session.messages
    Mod->>Mod: store newest answer in state
    Mod-->>You: $.ui.toast Pinned
    You->>CC: /compact
    CC->>Mod: session.compact manual
    alt nothing pinned
        Mod->>CC: next e unchanged
    else something pinned
        Mod->>CC: next with extra instructions
        CC->>Model: summarize with the rule
        Model-->>CC: summary
        CC-->>Mod: out with messages
        Mod->>CC: append pinned text to messages
        Mod-->>You: $.ui.toast kept
    end
```

The mod does not summarize anything. It tells the summarizer, through `instructions`, not to retell the pinned answers. Then it adds the pinned text to the new message list itself, so the words survive exactly. The pin is plugin state, read again at compaction time.

## How it works

- Event `session.start` and call `$.command.register`: add `/pin`.
- Event `command.run`: read the newest assistant message with `$.session.messages()`, store it in plugin state (`atom`, `update`) and show `$.ui.toast`.
- Event `session.compact` with matcher `{ trigger: 'manual' }`: runs for the `/compact` you type. It adds a rule to `instructions`, calls `next(e)`, and appends a message with the pinned text to `out.messages`.

Key lines in `mod/hooks/register.tsx`:

```tsx
const out = await next({ ...e, instructions: e.instructions ? `${e.instructions}\n${rule}` : rule })
if (out.skip) return out
return { ...out, messages: [...out.messages, { role: 'user', text: kept, toolUses: [] }] }
```

`lastAnswer` is a top-level function, because functions that take `$` must be.

From trials: a mod's own `$.session.compact({ instructions })` does not raise its own `session.compact` hook (a typed `/compact` does, with trigger `manual`), and it runs only between turns. So this demo uses the typed `/compact`.

## Try it

```
claude --plugin-dir ./21-compaction/mod
```

Ask for something, type `/pin`, chat a little, type `/compact`, then ask for the pinned text.

## Recorded on

Claude Code 2.1.336, model haiku, 110x44 terminal, by `python3 runner/record.py 21-compaction --rows 44`.
