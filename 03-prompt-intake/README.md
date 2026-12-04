# 03 Prompt intake: "Ask before guessing"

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

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'fontSize': '15px', 'actorBorder': '#555', 'signalColor': '#444', 'noteBkgColor': '#fff7cc', 'activationBkgColor': '#ffe0b2'}}}%%
sequenceDiagram
    box rgba(255, 105, 180, 0.18)
      actor You as 👤 You
    end
    box rgba(66, 135, 245, 0.18)
      participant CC as 🖥️ Claude Code
    end
    box rgba(255, 152, 0, 0.22)
      participant Mod as 🔌 The mod hooks
    end
    box rgba(156, 39, 176, 0.16)
      participant Model as 🧠 Model
    end
    You->>CC: type a prompt and press Enter
    CC->>Mod: prompt.submit with the text
    alt text matches the vague pattern
        Mod->>You: $.ui.ask Better how
        You-->>Mod: Faster
        Mod->>CC: $.ui.status intake made it Faster
        Mod->>CC: next with the rewritten text
    else clear prompt or slash command
        Mod->>CC: next with e unchanged
    end
    CC->>Model: start the turn with the text it got
    Note over Mod: a dismissed dialog passes the original text on
```

The mod sits between Enter and the turn. It never calls the model. It asks you one question, then rewrites the prompt with your answer before the turn begins.

## How it works

- Event `prompt.submit`: runs after Enter, before the prompt enters the session.
- Call `$.ui.ask(question, { header, options })`: opens the engine's own question dialog and resolves to the label you chose (or your "Other" text).
- Call `$.ui.status(text)`: writes the line under the prompt box.

Key lines in `mod/hooks/register.tsx`:

```tsx
if (e.command || e.isMeta || !VAGUE.test(e.text)) return next(e)
return next({ ...e, text: await sharpen($, e.text) })
```

`sharpen` is a top-level function, because functions that take `$` must be. It calls `$.ui.ask('Better how?', ...)` and builds the new text. A `catch` passes the original prompt on if the dialog is dismissed, and `.catch` on the hook does the same if the hook fails.

## Try it

```
claude --plugin-dir ./03-prompt-intake/mod
```

Type `make parse.py better` in a folder with a `parse.py` (see `seed/`).

## Recorded on

Claude Code 2.1.336, model haiku, 110x32 terminal, by `python3 runner/record.py 03-prompt-intake`.
