# 05 The prompt box: the draft that knows your repo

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

| | Plain Claude Code | With this mod |
|---|---|---|
| Draft while you type | Plain text | Parts of it painted by your code |
| Typeahead | History, `/` commands, file names | Rows from any source: here, TODOs found with `grep` |
| Text on Enter | Sent as typed | A hook can rewrite it first |
| Dim next-prompt suggestion | The engine's guess | Your code picks the text |

Plain Claude Code cannot colour part of the draft, add its own typeahead rows, or change the engine's suggestion.

## Behind the scenes

```mermaid
sequenceDiagram
    actor You
    participant CC as Claude Code
    participant Mod as The mod hooks
    participant Repo as Repo via grep
    participant Model
    You->>CC: type in the prompt box
    CC->>Mod: prompt.edit
    Mod->>CC: $.prompt.paint secret runs in red
    You->>CC: type hash after fix
    CC->>Mod: prompt.autocomplete
    Mod->>Repo: $.process.run grep TODO
    Repo-->>Mod: file, line and text rows
    Mod-->>CC: suggestion rows added
    You->>CC: press Enter
    CC->>Mod: prompt.submit
    Mod->>CC: next with secret replaced by placeholder
    CC->>Model: turn with the clean text
    CC->>Mod: prompt.suggest after the turn
    Mod->>Repo: grep TODO again
    Mod-->>CC: the second TODO as the dim suggestion
```

The mod works on the draft before it is a prompt: it paints it, adds typeahead rows and cleans it on Enter. The model only ever sees the cleaned text. The mod never calls the model.

## How it works

All code is in `mod/hooks/register.tsx`.

- `prompt.edit` runs after each edit. It paints with a list of decorations (start, end, colour). One run is the key. A second run has `virtualText`, which draws the note without adding it to the draft.

  ```ts
  const box = await next(e)
  const decorations = secretRuns(box.text)
  void $.prompt.paint({ text: box.text, decorations })
  return { ...box, decorations }
  ```

  The same list is also returned from the hook, so it stays painted on the same characters.
- `prompt.autocomplete` with `{ token: /^#/ }` runs only when the word at the caret starts with `#`. It calls `$.process.run` to `grep` for `TODO:` and returns one row each: `text` (what is written), `label` and `description`.
- `prompt.submit` rewrites the prompt with `next({ ...e, text })`. A `.catch` drops the prompt if the check breaks, so a key is never sent by accident.
- `prompt.suggest` with `{ origin: { kind: 'suggestion' } }` hears the engine's own guess after a turn. The hook replaces its text with the second open TODO.

Calls used: `$.process.run`, `$.prompt.paint`, `$.ui.status`.

Two calls from the feature list are not used here. `$.prompt.fill` put the placeholder into the box, but the engine then returned the original draft after it, so the demo rewrites at `prompt.submit` instead. `$.prompt.suggest` ran while the turn was still open and was refused, so the demo hooks the engine's suggestion.

## Try it

```
claude --plugin-dir ./05-prompt-box/mod
```

Run it in a folder that has `TODO:` comments in `.py` files. `05-prompt-box/seed/` is the folder used in the recording.

Recorded on Claude Code 2.1.336.
