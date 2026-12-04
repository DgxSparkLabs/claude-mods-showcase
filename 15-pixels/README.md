# 15 Pixels in a terminal: "The commit history, alive"

## What you will see

The demo folder has a git history of 70 commits by three authors over 60 days. Behind the transcript, a field of colored dots moves. This is Conway's Game of Life, and the first picture is made from the history: every commit puts a small five-cell shape on the field. Its left-to-right place is the commit's age, its height comes from the commit hash, and its color comes from the author. Above the prompt, a strip of 60 columns shows commits per day for the last 60 days, with the label `66 commits`.

You ask for a list of the months. While the model writes, the dots move and the last column of the strip (today) blinks. The text always stays on top: the dots show only in cells the interface left blank. Then you make a commit with `!git commit`, ask for the planets, and the strip and the field are made again from the new history.

![recording](recording.svg)

## What to look at

- The dots behind the answer text. They never cover a letter.
- The strip above the prompt: `commits/day, 60 days`, bars as tall as the day's commit count, and the count `66 commits` at its end (70 commits, 4 are older than 60 days).
- The field only moves while the model works. It rests when the prompt is idle.
- The recording shows colors in the 256-color palette, so the three author colors are close to the real ones.
- Not in the recording: an `Image` (a PNG drawn with the kitty graphics protocol) does not show in an SVG of terminal text. This demo does not use one. See "How it works".

## Plain Claude Code vs with this mod

- Plain: the screen holds text only. A status line is one line of text from a shell command. Nothing can draw under the text, and nothing can draw a picture made of cells.
- With the mod: a layer under the whole interface (`Underlay`) and a grid of colored cells (`Raster`) in the band above the prompt. `$.ui.blit` repaints a mounted Raster from a timer, so an animation does not need a render pass of the interface.

## How it works

- Event `session.start`: reads the commit graph and starts one timer, `$.clock.every(300, ...)`.
- Call `$.tool.call({ tool: 'Bash', command: "git log ..." })`: the commit list (hash, author, time). `$.tool.run` is in the types, but it is not a function in Claude Code 2.1.336, so the demo uses `$.tool.call`.
- Event `ui.render` with `{ component: 'Underlay' }`: answers a `Box` that holds one `Raster` as large as the window (`e.props.columns` by `e.props.rows`). A cell is a glyph, a foreground and a background, packed as three u32 numbers.
- Event `ui.render` with `{ component: 'AbovePrompt' }`: the band row, a `Text`, a 60 by 1 `Raster` and a count.
- Call `$.ui.blit({ requestId, key, cells })`: the timer repaints both Rasters. The Underlay's request id is `site:underlay` and its key is `life`; the band's is `site:band` and `strip`. Both blits are repainted by the engine without a render pass.
- Events `prompt.submit` and `turn.complete`: the field steps and the last column blinks only between them. `turn.complete` reads the history again and calls `$.ui.invalidate('ui.render')`.

Key lines in `mod/hooks/register.tsx`:

```tsx
$.ui.blit({ requestId: 'site:underlay', key: 'life', cells: paint(grid, gen) })
```

An `Image` would be one more element in the same trees: `<Image source=... alt="..." />`. It draws a PNG through the kitty graphics protocol (kitty, Ghostty) or iTerm2's inline images. A terminal screen capture to SVG keeps only text cells, so the demo could not show it, and it is left out.

One more thing that differs from the plan: a variable named `h` in a hook function hides the JSX factory and throws `h is not a function`. The demo names the height `rows`.

## Try it

```
claude --plugin-dir ./15-pixels/mod
```

Run it in a git repository with some history. Ask anything with a long answer and watch the field. The Underlay needs the fullscreen layout.

## Recorded on

Claude Code 2.1.336, model haiku, 110x44 terminal, by `python3 runner/record.py 15-pixels --rows 44`. The seed's `make_history.sh` creates the 70 commits in a second window at the start.
