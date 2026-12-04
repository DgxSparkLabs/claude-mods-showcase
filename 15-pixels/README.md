# 15 Pixels in a terminal: "Commit history plays Life"

[← 14 Telling the person](../14-telling-the-person/) · [All demos](../README.md#demos) · [16 Rows of your own →](../16-own-rows/)

Cell graphics, pictures and a layer under the interface.

## What you will see

The demo folder has a git history of 70 commits by three authors over 60 days. Behind the transcript, a field of colored dots moves. This is Conway's Game of Life, and the first picture is made from the history: every commit puts a small five-cell shape on the field. Its left-to-right place is the commit's age, its height comes from the commit hash, and its color comes from the author. Above the prompt, a strip of 60 columns shows commits per day for the last 60 days. Its count grows from `32 commits` to `66 commits` while the second window writes the history.

You ask for a list of the months. While the model writes, the dots move and the last column of the strip (today) blinks. The text always stays on top: the dots show only in cells the interface left blank. Then you make a commit with `!git commit`, ask for the planets, and the strip and the field are made again from the new history.

![recording](recording.svg)

## What to look at

- The dots behind the answer text. They never cover a letter.
- The strip above the prompt: `commits/day, 60 days`, bars as tall as the day's commit count, and the count at its end: `66 commits` (70 are made, 4 are older than 60 days), `67 commits` after the commit you make by hand.
- The field only moves while the model works. It rests when the prompt is idle.
- The recording shows colors in the 256-color palette, so the three author colors are close to the real ones.
- Not in the recording: an [`Image`](../docs/DOLLAR_REFERENCE.md#ref-image) (a PNG drawn with the kitty graphics protocol) does not show in an SVG of terminal text. This demo does not use one. See "How it works".

## Plain Claude Code vs with this mod

- Plain: the screen holds text only. A status line is one line of text from a shell command. Nothing can draw under the text, and nothing can draw a picture made of cells.
- With the mod: a layer under the whole interface ([`Underlay`](../docs/DOLLAR_REFERENCE.md#ref-underlay)) and a grid of colored cells ([`Raster`](../docs/DOLLAR_REFERENCE.md#ref-raster)) in the band above the prompt. [`$.ui.blit`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-blit) repaints a mounted Raster from a timer, so an animation does not need a render pass of the interface.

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
    box rgba(76, 175, 80, 0.18) 🛠️ git program
      participant Git as 🛠️ git program
    end
    box rgba(0, 188, 212, 0.18) 🖼️ Screen
      participant Screen as 🖼️ Screen
    end
    CC->>Mod: 1. the session opens - session.start
    Mod->>Git: 2. the mod runs git log through the Bash tool - $.tool.call
    Git-->>Mod: 3. the list of recent commits comes back
    Mod->>Mod: 4. each commit becomes a small pattern of dots
    CC->>Mod: 5. Claude Code asks what to draw behind the text - ui.render
    Mod-->>Screen: 6. coloured dots appear under the whole interface - Raster
    You->>CC: 7. you ask a question
    CC->>Mod: 8. the prompt is about to be sent - prompt.submit
    Note over Mod: it notes that the model is working
    CC->>CC: 9. the model works on the answer
    loop every 300 ms while the model works
        Mod->>Mod: 10. the dots live one step
        Mod-->>Screen: 11. the new dots are painted straight to the screen - $.ui.blit
        Mod->>CC: 12. the mod asks for a redraw so today blinks in the strip - $.ui.invalidate
    end
    CC->>Mod: 13. the answer is done - turn.complete
    Mod->>Git: 14. the mod reads git log again for new commits - $.tool.call
```

<details>
<summary>Step by step</summary>

1. The session opens, so the mod can start its timer. [`session.start`](../docs/DOLLAR_REFERENCE.md#event-group-session)
2. The mod runs `git log` as the Bash tool, to learn when and by whom the last 60 days of commits were made. [`$.tool.call`](../docs/DOLLAR_REFERENCE.md#noun-tool)
3. Git answers with one line per commit: hash, author and time.
4. The mod turns each commit into five dots, placed by its age and hash, coloured by its author. The dots play Conway's Game of Life, a simple rule set for growing and dying cells.
5. Claude Code asks the mod what to draw in the layer behind all text. [`ui.render`](../docs/DOLLAR_REFERENCE.md#event-group-ui) for [`Underlay`](../docs/DOLLAR_REFERENCE.md#render-site-underlay)
6. The mod answers with a [`Raster`](../docs/DOLLAR_REFERENCE.md#ref-raster), a grid of coloured cells as large as the window. [`Raster`](../docs/DOLLAR_REFERENCE.md#element-raster)
7. You ask the model something.
8. Claude Code lets the mod see the prompt first. The mod sets a flag that the model is working. [`prompt.submit`](../docs/DOLLAR_REFERENCE.md#event-group-prompt)
9. The model works on the answer. The mod never talks to it.
10. A timer fires every 300 ms, only while the model works. Each tick moves the dots one generation. [`$.clock.every`](../docs/DOLLAR_REFERENCE.md#noun-clock)
11. The mod paints the new dots at once, without a full render pass. This is cheap enough to run on a timer. [`$.ui.blit`](../docs/DOLLAR_REFERENCE.md#noun-ui)
12. The strip above the prompt shows commits per day. The mod asks for a redraw so today's column blinks. [`$.ui.invalidate`](../docs/DOLLAR_REFERENCE.md#noun-ui)
13. The answer is done. The dots rest and the blinking stops. [`turn.complete`](../docs/DOLLAR_REFERENCE.md#event-group-turn)
14. The mod reads `git log` again, because the model may have made a commit, and redraws the strip. [`$.tool.call`](../docs/DOLLAR_REFERENCE.md#noun-tool)

</details>

The two layers this mod creates are the dots under the text and the strip above the prompt. The strip is one column per day. The taller the column, the more commits that day.

The mod never talks to the model. It draws two layers: one under the whole interface and one in the band above the prompt. A timer moves the dots only while a turn runs. Commit data comes from running `git log` as a tool.

## How it works

- Event [`session.start`](../docs/DOLLAR_REFERENCE.md#ref-session-start): reads the commit graph and starts one timer, [`$.clock.every(300, ...)`](../docs/DOLLAR_REFERENCE.md#ref-dollar-clock-every).
- Call [`$.tool.call({ tool: 'Bash', command: "git log ..." })`](../docs/DOLLAR_REFERENCE.md#ref-dollar-tool-call): the commit list (hash, author, time). `$.tool.run` is in the types, but it is not a function in Claude Code 2.1.336, so the demo uses [`$.tool.call`](../docs/DOLLAR_REFERENCE.md#ref-dollar-tool-call).
- Event [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) with [`{ component: 'Underlay' }`](../docs/DOLLAR_REFERENCE.md#ref-underlay): answers a [`Box`](../docs/DOLLAR_REFERENCE.md#ref-box) that holds one [`Raster`](../docs/DOLLAR_REFERENCE.md#ref-raster) as large as the window (`e.props.columns` by `e.props.rows`). A cell is a glyph, a foreground and a background, packed as three u32 numbers.
- Event [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) with [`{ component: 'AbovePrompt' }`](../docs/DOLLAR_REFERENCE.md#ref-aboveprompt): the band row, a [`Text`](../docs/DOLLAR_REFERENCE.md#ref-text), a 60 by 1 [`Raster`](../docs/DOLLAR_REFERENCE.md#ref-raster) and a count.
- Call [`$.ui.blit({ requestId: 'site:underlay', key: 'life', cells })`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-blit): the timer repaints the Underlay's Raster without a render pass. It answers `{}`.
- The band's strip: [`$.ui.blit`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-blit) under `band`, `site:band` and eight other ids answered `{ deny: "no Raster of its own is mounted ..." }`, so the band's request id is not known. The strip is redrawn with [`$.ui.invalidate('ui.render')`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-invalidate) on the timer instead, which works.
- Events [`prompt.submit`](../docs/DOLLAR_REFERENCE.md#ref-prompt-submit) and [`turn.complete`](../docs/DOLLAR_REFERENCE.md#ref-turn-complete): the field steps and the last column blinks only between them. [`turn.complete`](../docs/DOLLAR_REFERENCE.md#ref-turn-complete) reads the history again and calls [`$.ui.invalidate('ui.render')`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-invalidate).

Key lines in `mod/hooks/register.tsx`:

```tsx
$.ui.blit({ requestId: 'site:underlay', key: 'life', cells: paint(grid, gen) })
```

An [`Image`](../docs/DOLLAR_REFERENCE.md#ref-image) would be one more element in the same trees: [`<Image source=... alt="..." />`](../docs/DOLLAR_REFERENCE.md#ref-image). It draws a PNG through the kitty graphics protocol (kitty, Ghostty) or iTerm2's inline images. A terminal screen capture to SVG keeps only text cells, so the demo could not show it, and it is left out.

## Try it

```
claude --plugin-dir ./15-pixels/mod
```

Run it in a git repository with some history. Ask anything with a long answer and watch the field. The Underlay needs the fullscreen layout.

## Limits

- A variable named `h` in a hook function hides the JSX factory and throws `h is not a function`. The demo names the height `rows`.
- The seed's `make_history.sh` creates the 70 commits in a second window at the start.

## Recorded on

Claude Code 2.1.336, model Haiku, terminal 110x44. To record again: `python3 runner/record.py 15-pixels --rows 44`.

## Interfaces used

Generated by `python3 tools/crosslink.py`. Each item: its full entry in the `$` reference, then the line in this demo that uses it.

- [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) · [`mod/hooks/register.tsx` line 113](mod/hooks/register.tsx#L113)
- [`prompt.submit`](../docs/DOLLAR_REFERENCE.md#ref-prompt-submit) · [`mod/hooks/register.tsx` line 127](mod/hooks/register.tsx#L127)
- [`session.start`](../docs/DOLLAR_REFERENCE.md#ref-session-start) · [`mod/hooks/register.tsx` line 106](mod/hooks/register.tsx#L106)
- [`turn.complete`](../docs/DOLLAR_REFERENCE.md#ref-turn-complete) · [`mod/hooks/register.tsx` line 132](mod/hooks/register.tsx#L132)
- [`$.ui.invalidate`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-invalidate) · [`mod/hooks/register.tsx` line 113](mod/hooks/register.tsx#L113)
- [`$.ui.blit`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-blit) · [`mod/hooks/register.tsx` line 118](mod/hooks/register.tsx#L118)
- [`$.ui.resolve`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-resolve) · [`mod/hooks/register.tsx` line 140](mod/hooks/register.tsx#L140)
- [`$.tool.call`](../docs/DOLLAR_REFERENCE.md#ref-dollar-tool-call) · [`mod/hooks/register.tsx` line 21](mod/hooks/register.tsx#L21)
- [`$.clock.every`](../docs/DOLLAR_REFERENCE.md#ref-dollar-clock-every) · [`mod/hooks/register.tsx` line 109](mod/hooks/register.tsx#L109)
- [`AbovePrompt`](../docs/DOLLAR_REFERENCE.md#ref-aboveprompt) · [`mod/hooks/register.tsx` line 151](mod/hooks/register.tsx#L151)
- [`Underlay`](../docs/DOLLAR_REFERENCE.md#ref-underlay) · [`mod/hooks/register.tsx` line 139](mod/hooks/register.tsx#L139)
- [`Box`](../docs/DOLLAR_REFERENCE.md#ref-box) · [`mod/hooks/register.tsx` line 145](mod/hooks/register.tsx#L145)
- [`Text`](../docs/DOLLAR_REFERENCE.md#ref-text) · [`mod/hooks/register.tsx` line 156](mod/hooks/register.tsx#L156)
- [`Raster`](../docs/DOLLAR_REFERENCE.md#ref-raster) · [`mod/hooks/register.tsx` line 146](mod/hooks/register.tsx#L146)

[← 14 Telling the person](../14-telling-the-person/) · [All demos](../README.md#demos) · [16 Rows of your own →](../16-own-rows/)
