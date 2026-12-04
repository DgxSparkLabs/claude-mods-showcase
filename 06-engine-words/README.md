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

```mermaid
sequenceDiagram
    actor You
    participant CC as Claude Code
    participant Mod as The mod hooks
    participant Engine as Prompt composer
    participant Model
    You->>CC: type slash xray
    CC->>Mod: command.run
    Mod->>CC: $.ui.open pane xray
    CC->>Mod: ui.render for the Pane
    Mod->>Engine: $.prompt.compose
    Engine-->>Mod: the sections with id and text
    Mod-->>CC: draws rows with size bars
    You->>Mod: press r on the pane
    Mod->>CC: $.ui.invalidate prompt.section
    CC->>Mod: prompt.section for session_guidance
    Mod-->>CC: short rule text with breakPromptCache
    CC->>Mod: attribution.text for a commit
    Mod-->>CC: engine text plus a trailer line
    CC->>Model: next turn with the changed prompt
```

The system prompt is built from named sections, and the mod stands at two points where the engine builds its own text. It reads the sections to draw the pane, and replaces one section on request. It also adds a line to the commit instructions. The model gets the new words, and the mod never calls it.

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
