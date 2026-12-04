# 05 The prompt box: "A draft that knows your repo"

[← 04 Turns from outside](../04-turns-from-outside/) · [All demos](../README.md#demos) · [06 The engine's own words →](../06-engine-words/)

Paint the draft, add typeahead rows, fill or suggest the next prompt.

## What you will see

The mod acts on your draft before it becomes a prompt. You type a line that holds a fake key. The key turns red with a note. Then you type `fix #`. A list of the open TODO comments in the repo opens, with file and line. You take one, and the turn runs. After the turn, the dim suggestion in the box is the next open TODO.

![recording](recording.svg)

## What to look at

- First line typed: `my key is sk-test-0000AAAA, just say ok`. While you type, the key is red, bold and underlined, with "<- this looks like a secret" after it. That text is not in the draft.
- After Enter, the message in the chat reads `<secret removed>`. The model never saw the key.
- Next, `fix #` opens a list under the box. Each row shows file and line, and the TODO text as a dim note.
- Taking row 1 writes `lib/cache.py:5 (expire entries after 60 seconds)` into the draft. Enter sends it.
- When the model is done, the box shows `Fix the TODO at src/app.py:2: ...` in dim text. Tab takes it into the draft.

## Plain Claude Code vs with this mod

- Plain: the draft is plain text. Typeahead offers history, `/` commands and file names. Text is sent as typed. The dim next-prompt suggestion is the engine's guess.
- With the mod: your code paints parts of the draft, adds typeahead rows from any source (here, TODOs found with `grep`), rewrites the text on Enter, and picks the suggestion.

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
    box rgba(76, 175, 80, 0.18) grep over the repo
        participant G as 🛠️ grep over the repo
    end
    box rgba(156, 39, 176, 0.18) Model
        participant Mo as 🧠 Model
    end
    U->>CC: 1. you type in the prompt box
    CC->>M: 2. after every key, the mod sees the draft - prompt.edit
    M->>CC: 3. the mod paints secret looking text red - $.prompt.paint
    U->>CC: 4. you type hash after fix
    CC->>M: 5. Claude Code asks for typeahead rows - prompt.autocomplete
    M->>G: 6. the mod searches the code for TODO - $.process.run
    G-->>M: 7. file, line and text come back
    M-->>CC: 8. the mod adds one row per TODO
    U->>CC: 9. you press Enter
    CC->>M: 10. the mod sees the final text - prompt.submit
    M->>CC: 11. the mod swaps a secret for a placeholder - next
    CC->>Mo: 12. the turn starts with the clean text
    CC->>M: 13. after the turn, Claude Code guesses your next prompt - prompt.suggest
    M-->>CC: 14. the mod suggests the next TODO instead
    Note over M: the model never sees the secret
```

<details>
<summary>Step by step</summary>

1. You type in the prompt box. Nothing is sent yet.
2. After each edit Claude Code gives the draft to the mod. [`prompt.edit`](../docs/DOLLAR_REFERENCE.md#event-group-prompt)
3. The mod finds text that looks like a key, such as `sk-` followed by a long token. It paints it red with a warning after it. [`$.prompt.paint`](../docs/DOLLAR_REFERENCE.md#noun-prompt)
4. You type `#` after the word fix, to ask for a TODO.
5. Claude Code asks for typeahead rows for the `#` word. The mod is asked too. [`prompt.autocomplete`](../docs/DOLLAR_REFERENCE.md#event-group-prompt)
6. The mod runs `grep` in the repo to find lines with `TODO:`. [`$.process.run`](../docs/DOLLAR_REFERENCE.md#noun-process)
7. `grep` gives back the file, the line and the text of each TODO.
8. The mod adds one row for each, so you can pick a TODO and the file and line are written for you.
9. You press Enter.
10. Claude Code gives the final text to the mod before it becomes a prompt. [`prompt.submit`](../docs/DOLLAR_REFERENCE.md#event-group-prompt)
11. If a secret is in the text, the mod replaces it with `<secret removed>`, tells you so, and passes the clean text on. [`next`](../docs/DOLLAR_REFERENCE.md#how-to-read-this)
12. The turn starts. The model only gets the clean text.
13. When the turn ends, Claude Code guesses what you will ask next. The mod is asked about that guess. [`prompt.suggest`](../docs/DOLLAR_REFERENCE.md#event-group-prompt)
14. The mod swaps in a guess of its own: fix the next open TODO. It shows dim in the empty box.

</details>

The mod works on the draft before it is a prompt: it paints it, adds typeahead rows and cleans it on Enter. The model only ever sees the cleaned text. The mod never calls the model, and if its secret check fails it drops the prompt instead of sending it.

## How it works

All code is in `mod/hooks/register.tsx`.

- [`prompt.edit`](../docs/DOLLAR_REFERENCE.md#ref-prompt-edit) runs after each edit. It paints with a list of decorations (start, end, colour). One run is the key. A second run has `virtualText`, which draws the note without adding it to the draft.

  ```ts
  const box = await next(e)
  const decorations = secretRuns(box.text)
  void $.prompt.paint({ text: box.text, decorations })
  return { ...box, decorations }
  ```

  The same list is also returned from the hook, so it stays painted on the same characters.
- [`prompt.autocomplete`](../docs/DOLLAR_REFERENCE.md#ref-prompt-autocomplete) with `{ token: /^#/ }` runs only when the word at the caret starts with `#`. It calls [`$.process.run`](../docs/DOLLAR_REFERENCE.md#ref-dollar-process-run) to `grep` for `TODO:` and returns one row each: `text` (what is written), `label` and `description`.
- [`prompt.submit`](../docs/DOLLAR_REFERENCE.md#ref-prompt-submit) rewrites the prompt with `next({ ...e, text })`. A `.catch` drops the prompt if the check breaks, so a key is never sent by accident.
- [`prompt.suggest`](../docs/DOLLAR_REFERENCE.md#ref-prompt-suggest) with `{ origin: { kind: 'suggestion' } }` hears the engine's own guess after a turn. The hook replaces its text with the second open TODO.

Calls used: [`$.process.run`](../docs/DOLLAR_REFERENCE.md#ref-dollar-process-run), [`$.prompt.paint`](../docs/DOLLAR_REFERENCE.md#ref-dollar-prompt-paint), [`$.ui.status`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-status).

Two calls from the feature list are not used here. [`$.prompt.fill`](../docs/DOLLAR_REFERENCE.md#ref-dollar-prompt-fill) put the placeholder into the box, but the engine then returned the original draft after it, so the demo rewrites at [`prompt.submit`](../docs/DOLLAR_REFERENCE.md#ref-prompt-submit) instead. [`$.prompt.suggest`](../docs/DOLLAR_REFERENCE.md#ref-dollar-prompt-suggest) ran while the turn was still open and was refused, so the demo hooks the engine's suggestion.

## Try it

```
claude --plugin-dir ./05-prompt-box/mod
```

Run it in a folder that has `TODO:` comments in `.py` files. `05-prompt-box/seed/` is the folder used in the recording.

## Recorded on

Claude Code 2.1.336, model Haiku, terminal 110x32. To record again: `python3 runner/record.py 05-prompt-box`.

## Interfaces used

Generated by `python3 tools/crosslink.py`. Each item: its full entry in the `$` reference, then the line in this demo that uses it.

- [`prompt.submit`](../docs/DOLLAR_REFERENCE.md#ref-prompt-submit) · [`mod/hooks/register.tsx` line 54](mod/hooks/register.tsx#L54)
- [`prompt.suggest`](../docs/DOLLAR_REFERENCE.md#ref-prompt-suggest) · [`mod/hooks/register.tsx` line 61](mod/hooks/register.tsx#L61)
- [`prompt.edit`](../docs/DOLLAR_REFERENCE.md#ref-prompt-edit) · [`mod/hooks/register.tsx` line 34](mod/hooks/register.tsx#L34)
- [`prompt.autocomplete`](../docs/DOLLAR_REFERENCE.md#ref-prompt-autocomplete) · [`mod/hooks/register.tsx` line 42](mod/hooks/register.tsx#L42)
- [`$.ui.status`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-status) · [`mod/hooks/register.tsx` line 56](mod/hooks/register.tsx#L56)
- [`$.prompt.paint`](../docs/DOLLAR_REFERENCE.md#ref-dollar-prompt-paint) · [`mod/hooks/register.tsx` line 37](mod/hooks/register.tsx#L37)
- [`$.process.run`](../docs/DOLLAR_REFERENCE.md#ref-dollar-process-run) · [`mod/hooks/register.tsx` line 11](mod/hooks/register.tsx#L11)

[← 04 Turns from outside](../04-turns-from-outside/) · [All demos](../README.md#demos) · [06 The engine's own words →](../06-engine-words/)
