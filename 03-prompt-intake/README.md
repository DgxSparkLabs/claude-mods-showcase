# 03 Prompt intake: "A question before the guess"

[← 02 Permission verdicts](../02-permission-verdicts/) · [All demos](../README.md#demos) · [04 Turns from outside →](../04-turns-from-outside/)

Hold, question, rewrite or refuse a prompt before the turn starts.

## What you will see

You type a vague prompt: `make parse.py better`. Before the model sees it, a question dialog opens: "Better how?" with Faster, Shorter, Safer and Other. The recording picks "Faster". The transcript then shows your prompt rewritten with the answer, and the turn starts. The second prompt, `add a test for parse.py`, is not vague. It passes through untouched and no dialog opens.

![recording](recording.svg)

## What to look at

- The dialog "Better how?" appears right after Enter, before any "thinking" line.
- The transcript line reads: `make parse.py better, with one goal: faster. Do not change what the code does.` That is the prompt the model got.
- The status line shows `intake: made it "Faster"`.
- The second prompt starts a turn at once. The mod did nothing to it.

## Plain Claude Code vs with this mod

- Plain: a `UserPromptSubmit` hook can block a prompt or add context. It cannot ask you a question and rewrite the prompt with your answer.
- With the mod: the hook sits between Enter and the turn. It talks to you first, so the model spends no token on a guess.
- If you dismiss the dialog, your prompt still runs as you typed it. Nothing is lost.

## Behind the scenes

How to read this: time runs top to bottom. Each coloured column is one actor. Arrows are messages; the step numbers match the list below.

```mermaid
sequenceDiagram
    box rgba(233, 30, 99, 0.18) You
        participant U as 👤 You
    end
    box rgba(33, 150, 243, 0.18) Claude Code
        participant CC as 🖥️ Claude Code
    end
    box rgba(255, 152, 0, 0.18) The mod
        participant M as 🔌 The mod
    end
    box rgba(156, 39, 176, 0.18) Model
        participant Mo as 🧠 Model
    end
    U->>CC: 1. you type a prompt and press Enter
    CC->>M: 2. Claude Code shows the mod your text first - prompt.submit
    alt the text is vague, like make it better
        M->>U: 3. the mod asks you Better how - $.ui.ask
        U-->>M: 4. you pick Faster
        M->>CC: 5. the mod shows a line under the prompt - $.ui.status
        M->>CC: 6. the mod hands on a rewritten prompt - next
    else the text is clear or a slash command
        M->>CC: 7. the mod hands on your text as it is - next
    end
    CC->>Mo: 8. the turn starts with the text it got
    Note over M: if you close the dialog, your own text goes on
```

<details>
<summary>Step by step</summary>

1. You type a prompt, for example `make parse.py better`, and press Enter.
2. Before the prompt becomes a turn, Claude Code gives the text to the mod. [`prompt.submit`](../docs/DOLLAR_REFERENCE.md#event-group-prompt)
3. The text is vague: it says "better" but not how. The mod opens a question dialog, "Better how?", with three choices. [`$.ui.ask`](../docs/DOLLAR_REFERENCE.md#noun-ui)
4. You pick one, here "Faster". You can also type your own answer under "Other".
5. The mod writes a short note under the prompt box, `intake: made it "Faster"`. [`$.ui.status`](../docs/DOLLAR_REFERENCE.md#noun-ui)
6. The mod adds your answer to the prompt and passes the new text on. [`next`](../docs/DOLLAR_REFERENCE.md#how-to-read-this)
7. If the prompt is clear, or is a slash command, the mod passes it on with no change. [`next`](../docs/DOLLAR_REFERENCE.md#how-to-read-this)
8. The turn starts. The model only sees the final text, so it never has to guess what "better" means.

</details>

The question dialog is the engine's own. The mod adds no tool and no command.

The mod sits between Enter and the turn. It never calls the model. It asks you one question, then rewrites the prompt with your answer before the turn begins. If you close the dialog, or the mod fails, the prompt runs as you typed it.

## How it works

- Event [`prompt.submit`](../docs/DOLLAR_REFERENCE.md#ref-prompt-submit): runs after Enter, before the prompt enters the session.
- Call [`$.ui.ask(question, { header, options })`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-ask): opens the engine's own question dialog and resolves to the label you chose (or your "Other" text).
- Call [`$.ui.status(text)`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-status): writes the line under the prompt box.

Key lines in `mod/hooks/register.tsx`:

```tsx
if (e.command || e.isMeta || !VAGUE.test(e.text)) return next(e)
return next({ ...e, text: await sharpen($, e.text) })
```

`sharpen` takes `$`. The API needs such a helper at the top level of the module, outside the hooks. It calls [`$.ui.ask('Better how?', ...)`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-ask) and builds the new text. A `catch` passes the original prompt on if the dialog is dismissed, and `.catch` on the hook does the same if the hook fails.

## Try it

```
claude --plugin-dir ./03-prompt-intake/mod
```

Type `make parse.py better` in a folder with a `parse.py` (see `seed/`).

## Recorded on

Claude Code 2.1.336, model Haiku, terminal 110x32. To record again: `python3 runner/record.py 03-prompt-intake`.

## Interfaces used

Generated by `python3 tools/crosslink.py`. Each item: its full entry in the `$` reference, then the line in this demo that uses it.

- [`prompt.submit`](../docs/DOLLAR_REFERENCE.md#ref-prompt-submit) · [`mod/hooks/register.tsx` line 17](mod/hooks/register.tsx#L17)
- [`$.ui.ask`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-ask) · [`mod/hooks/register.tsx` line 8](mod/hooks/register.tsx#L8)
- [`$.ui.status`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-status) · [`mod/hooks/register.tsx` line 12](mod/hooks/register.tsx#L12)

[← 02 Permission verdicts](../02-permission-verdicts/) · [All demos](../README.md#demos) · [04 Turns from outside →](../04-turns-from-outside/)
