# 06 The engine's own words: "System prompt X-ray"

## What you will see

You ask "Explain git rebase." The answer is a long list. Then you type `/xray`. A pane opens beside the chat and lists the 11 sections of the system prompt, each with its id, its size in characters and a bar. You move down and press Enter on `action_caution`, and its text shows under the list. You press `r`: the section `session_guidance` is replaced by one short rule ("Answer in at most 2 sentences. Never use lists or headings."), its size drops from 921 to 59 and the row says `(rewritten)`. You ask the same question again and the answer is two sentences. Last, the model commits `README.md`, and the commit message ends with a trailer line that the mod added to the engine's commit instructions.

![recording](recording.svg)

## What to look at

- The pane rows: `lean_body`, `memory`, `session_guidance` and the rest. These are the texts the model reads before your first word. Plain Claude Code never shows them.
- The row `session_guidance` after pressing `r`: `59 ... (rewritten)`, and the toast "Rewrite saved".
- The same prompt, asked twice: a long answer with bullets, then a short answer.
- The last output, `git log -1`: the line `Prompt-Edited-By: xray (system prompt section session_guidance)` under the usual `Co-Authored-By` line.

## Plain Claude Code vs with this mod

- Plain: you can append text to the system prompt (`--append-system-prompt`, `CLAUDE.md`). You cannot see the sections the engine wrote, and you cannot change one of them or the commit trailer text.
- With the mod: you read each section as the engine composes it, replace one by its id, and rewrite the text the engine asks the model to put in commits.
- A rewrite of a section normally waits for a new thread, because a changed system prompt breaks the prompt cache. The mod asks for it at once with `breakPromptCache: true`, and the engine prints a dim line that names the mod.

## Behind the scenes

How to read this: time runs top to bottom. Each coloured column is one actor. Arrows are messages; the step numbers match the list below.

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'fontSize': '15px', 'noteBkgColor': '#fff7cc'}}}%%
sequenceDiagram
    box rgb(255, 228, 240) You
        participant U as 👤 You
    end
    box rgb(227, 242, 253) Claude Code
        participant CC as 🖥️ Claude Code
    end
    box rgb(255, 236, 204) The mod
        participant M as 🔌 The mod
    end
    box rgb(232, 245, 233) Prompt builder
        participant E as ⚙️ Prompt builder
    end
    box rgb(224, 247, 250) Pane xray
        participant P as 🖼️ Pane xray
    end
    box rgb(237, 231, 246) Model
        participant Mo as 🧠 Model
    end
    U->>CC: 1. you type slash xray
    CC->>M: 2. Claude Code runs the command - command.run
    M->>P: 3. the mod opens a pane called xray - $.ui.open
    CC->>M: 4. Claude Code asks what to draw in the pane - ui.render
    M->>E: 5. the mod asks for the prompt as the engine builds it - $.prompt.compose
    E-->>M: 6. a list of sections, each with an id and text
    M-->>P: 7. the mod draws a row and a size bar for each
    U->>P: 8. you press r on the pane
    M->>CC: 9. the mod says prompt sections are out of date - $.ui.invalidate
    CC->>M: 10. Claude Code asks for the section session_guidance again - prompt.section
    M-->>CC: 11. the mod gives a short rule and breaks the cache - text
    CC->>M: 12. Claude Code asks for the commit text - attribution.text
    M-->>CC: 13. the engine text plus one trailer line
    CC->>Mo: 14. the next turn uses the changed prompt
```

**Step by step**

1. You type `/xray`.
2. Claude Code runs the command. The mod added it when the session started. [`command.run`](../docs/DOLLAR_REFERENCE.md#event-group-command)
3. The mod opens a side pane titled "System prompt X-ray". [`$.ui.open`](../docs/DOLLAR_REFERENCE.md#noun-ui)
4. Claude Code asks the mod what to draw in the pane. [`ui.render`](../docs/DOLLAR_REFERENCE.md#event-group-ui)
5. The mod asks the engine for the system prompt, split in its named sections. [`$.prompt.compose`](../docs/DOLLAR_REFERENCE.md#noun-prompt)
6. The engine answers with the list: for each section, its id and its text.
7. The mod draws one row per section with its size in characters and a bar. You can click a row to read it.
8. You press `r`. The rewrite is on.
9. The mod tells Claude Code to ask again for the prompt sections. [`$.ui.invalidate`](../docs/DOLLAR_REFERENCE.md#noun-ui)
10. Claude Code asks for the section `session_guidance`. [`prompt.section`](../docs/DOLLAR_REFERENCE.md#event-group-prompt)
11. The mod replaces it with a short rule, "answer in at most 2 sentences". It also forces the next turn to send it, as a cache break.
12. When Claude Code builds the commit instructions, it asks the mod for the text. [`attribution.text`](../docs/DOLLAR_REFERENCE.md#event-group-attribution)
13. The mod keeps the engine text and adds one line: end the commit with a `Prompt-Edited-By` trailer.
14. The next turn goes to the model with the changed words.

`/xray` is a command the mod adds. It opens the pane, which lists every section of the system prompt with its size. The button `r` turns the rewrite of one section on and off.

The system prompt is built from named sections. The mod stands at two points where the engine builds its own text. It reads the sections to draw the pane and replaces one section when you ask. It also adds a line to the commit instructions. The model gets the new words, and the mod never calls it.

## How it works

- Event `session.start` and call `$.command.register`: add `/xray`.
- Event `command.run` and call `$.ui.open`: open the pane (focus on, Esc closes).
- Call `$.prompt.compose()`: returns the sections as they will be sent (`id`, `text`, `scope`). The pane draws one button per section; Enter on a button stores its id in plugin state.
- Event `prompt.section` with matcher `{ name: 'session_guidance' }`: answers `{ text, breakPromptCache: true }` while the rewrite is on. The button calls `$.ui.invalidate('prompt.section')` after it flips the state.
- Event `attribution.text` with matcher `{ kind: 'commit' }`: adds a second trailer line to the engine's text.
- Event `ui.render` for the `Pane`: draws the list, the text of the picked section and the `r` button (a `hotkey`).

Key lines in `mod/hooks/register.tsx`:

```tsx
on('prompt.section', { name: TARGET }, async ($, e, next) => {
  if (!(await read($, rewrite))) return next(e)
  return { text: RULE, breakPromptCache: true }
})
```

`sections` is a top-level function, because functions that take `$` must be.

Three things differ from the first plan:

- The plan said the new rule starts after `/clear`. In a trial, `/clear` did not make the engine send the changed section: the answer stayed long. `breakPromptCache: true` did work, so the demo uses it and skips `/clear`.
- The plan said the trailer lists the tools the session used. The commit text is composed once per thread, so a live list stayed empty. The trailer names a fact that stays true all session instead.
- A `prompt.compose` hook changed the prompt when it was always on, but a toggle during the session did not reach the model, so the demo uses `prompt.section`. The pane still reads `$.prompt.compose()`.

## Try it

```
claude --plugin-dir ./06-engine-words/mod
```

Run `/xray`, move with Tab and the arrow keys, press Enter on a section, press `r`, then ask any question with a long answer. Press `r` again to undo.

## Recorded on

Claude Code 2.1.336, model haiku, 110x44 terminal, by `python3 runner/record.py 06-engine-words --rows 44`.
