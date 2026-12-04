# 25 Version control, any system: "Isolation without Git"

[← 23 The host](../23-host/) · [All demos](../README.md#demos) · [26 Classic hooks →](../26-classic-hooks/)

Isolated working copies for agents outside Git; custom diff and status.

## What you will see

The demo folder holds a small marker file, `.snap`, and two text files. The mod claims the folder by that marker, before Git is asked. The recorder also runs `git init` in the folder it records in, but the mod's answer does not depend on it. You ask the model to start two subagents, each in its own isolated copy. One subagent adds the line `SPRING FAIR 2027` at the top of `a.txt`. The other only reads `b.txt`. Both finish. The model reports that the edit sits in a copy under `/tmp/snap-copies/`, and that your own `a.txt` did not change. Then you type `/copies`. A pane lists the one copy that is left, `modified a.txt`, and a short log of what the mod did: it made two copies, checked them, and removed the clean one.

![recording](recording.svg)

## What to look at

- The model's report: the edit is "in its worktree at /tmp/snap-copies/...", and the main `a.txt` is unchanged. No Git worktree was made.
- The pane after `/copies`: `Copies of this folder: 1`, then `modified a.txt`.
- The log lines in the pane: `made copy agent-...` twice, `checked ...: no change`, `checked ...: modified a.txt`, `removed agent-... (clean)`. The copy that only read a file is gone. The copy that holds work stays.

## Plain Claude Code vs with this mod

- Plain: a subagent started with `isolation: "worktree"` needs a Git repository. In any other folder there is no isolation.
- With the mod: the mod answers four questions the engine asks (which system is here, make a copy, what changed, remove it). The copy can be anything the mod can make: here a plain folder copy, for a design folder or another version control system.
- The engine keeps the rules. It keeps a copy that holds a change and asks the mod to remove only a clean one.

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
    box rgba(156, 39, 176, 0.18) Subagents
        participant A as 🤖 Two subagents
    end
    box rgba(255, 152, 0, 0.18) The mod
        participant M as 🔌 The mod
    end
    box rgba(76, 175, 80, 0.18) Copies folder
        participant F as 💾 Copies folder
    end
    box rgba(0, 188, 212, 0.18) Pane copies
        participant P as 🖼️ Pane copies
    end
    U->>CC: 1. you ask for two subagents in isolated copies
    CC->>M: 2. which system keeps this folder - vcs.detect
    M-->>CC: 3. snap, because the folder has a .snap file
    CC->>M: 4. make a separate copy for each subagent - vcs.isolate
    M->>F: 5. the mod copies the folder, twice - $.process.run
    CC->>A: 6. each subagent starts in its own copy
    A->>F: 7. one subagent edits a.txt in its copy
    CC->>M: 8. the subagents ended, what changed - vcs.status
    M->>F: 9. the mod compares the files with the list taken at copy time
    M-->>CC: 10. one copy is clean, one has a modified a.txt
    CC->>M: 11. take the clean copy away - vcs.release
    M->>F: 12. the mod deletes the clean copy only
    U->>CC: 13. you type slash copies
    CC->>M: 14. run the command - command.run
    M->>P: 15. open a pane with the copies and the log - $.ui.open
```

<details>
<summary>Step by step</summary>

1. You ask the model to start two subagents, both isolated. The model uses the Agent tool with `isolation: "worktree"`.
2. Before the first copy, Claude Code asks which version control system keeps the folder. [`vcs.detect`](../docs/DOLLAR_REFERENCE.md#event-group-vcs)
3. The mod looks for a `.snap` file in the folder or above it. It finds one and answers "snap". Git is not asked.
4. Claude Code asks for an isolated copy for each subagent. [`vcs.isolate`](../docs/DOLLAR_REFERENCE.md#event-group-vcs)
5. The mod copies the folder to `/tmp/snap-copies/`, outside the project. It also saves a checksum list of the files, so later it can tell what changed. [`$.process.run`](../docs/DOLLAR_REFERENCE.md#noun-process)
6. Each subagent starts with its own copy as its working folder.
7. The editing subagent adds a line to `a.txt`. This changes only its copy. The other subagent only reads.
8. When a subagent ends, Claude Code asks what its copy holds, to decide whether it can be removed. [`vcs.status`](../docs/DOLLAR_REFERENCE.md#event-group-vcs)
9. The mod takes the checksum list again and compares it with the one from step 5.
10. The answer is "no change" for the reader and "modified a.txt" for the editor. A copy with a change is kept, so the work is not lost.
11. For the clean copy, Claude Code asks the mod to remove it. [`vcs.release`](../docs/DOLLAR_REFERENCE.md#event-group-vcs)
12. The mod deletes that folder, and only if it lies under `/tmp/snap-copies/`.
13. You type `/copies`. The mod added this command when the session started: it shows the copies of this folder and what the mod did.
14. Claude Code runs the command. [`command.run`](../docs/DOLLAR_REFERENCE.md#event-group-command)
15. The mod opens a pane and draws, for each copy, its status and the last log lines. It asks [`$.vcs.list`](../docs/DOLLAR_REFERENCE.md#ref-dollar-vcs-list) and [`$.vcs.status`](../docs/DOLLAR_REFERENCE.md#ref-dollar-vcs-status) for that. [`$.ui.open`](../docs/DOLLAR_REFERENCE.md#noun-ui)

</details>

The engine never copies or deletes anything for a copy the mod made. It asks four questions and trusts the answers. The mod can therefore use any tool to copy and compare: here `tar` and `cksum`, for another system its own command line. The engine still protects the work: a copy with a change is kept.

## How it works

- Event [`vcs.detect`](../docs/DOLLAR_REFERENCE.md#ref-vcs-detect): finds the nearest folder with `.snap`, answers `{ vcs: 'snap', root, ... }` there, passes on with `next(e)` elsewhere.
- Event [`vcs.isolate`](../docs/DOLLAR_REFERENCE.md#ref-vcs-isolate): claims only a folder with `.snap` (else `next(e)`). Copies it with `tar` to `/tmp/snap-copies/<folder>/<name>` and answers `{ path, vcs: 'snap', revision }`.
- Event [`vcs.status`](../docs/DOLLAR_REFERENCE.md#ref-vcs-status) with matcher `{ vcs: 'snap' }`: compares a fresh checksum list with `.snap-base`, answers `{ changes, unpublished: 0 }`.
- Event [`vcs.release`](../docs/DOLLAR_REFERENCE.md#ref-vcs-release) with matcher `{ vcs: 'snap' }`: removes a clean copy and answers `{ isReleased: true }`, or `{ kept }` when it finds a change.
- Event [`vcs.list`](../docs/DOLLAR_REFERENCE.md#ref-vcs-list) and call [`$.vcs.list`](../docs/DOLLAR_REFERENCE.md#ref-dollar-vcs-list): add the mod's copies to what the engine lists.
- Command `/copies` ([`$.command.register`](../docs/DOLLAR_REFERENCE.md#ref-dollar-command-register), [`command.run`](../docs/DOLLAR_REFERENCE.md#ref-command-run), [`$.ui.open`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-open)) and event [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) for the pane. The pane calls [`$.vcs.list`](../docs/DOLLAR_REFERENCE.md#ref-dollar-vcs-list) and [`$.vcs.status`](../docs/DOLLAR_REFERENCE.md#ref-dollar-vcs-status), and reads a small `log.txt` that the hooks append to. State atoms are not available there, because these hooks run when no session is bound.

Key lines in `mod/hooks/register.tsx`:

```tsx
on('vcs.isolate', async ($, e, next) => {
  if (!(await $.fs.exists(`${e.from}/.snap`))) return next(e)
  const path = `${base(e.from)}/${e.name}`
  // tar the folder to `path`, then write the checksum list `.snap-base`
  return { path, vcs: 'snap', revision: 'snap-0' }
})
```

## Try it

```
claude --plugin-dir ./25-version-control/mod
```

In a folder with a `.snap` file, ask for subagents with `isolation: "worktree"`, then type `/copies`. Copies live in `/tmp/snap-copies/`.

## Limits

- A copy that holds a change is kept by the engine without calling [`vcs.release`](../docs/DOLLAR_REFERENCE.md#ref-vcs-release), so the log has no "kept" line. The pane shows the kept copy instead.
- A local variable named `h` breaks the pane render (`h is not a function`), because the JSX call uses that name.

## Recorded on

Claude Code 2.1.336, model Haiku, terminal 110x44. To record again: `python3 runner/record.py 25-version-control --rows 44`.

## Interfaces used

Generated by `python3 tools/crosslink.py`. Each item: its full entry in the `$` reference, then the line in this demo that uses it.

- [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) · [`mod/hooks/register.tsx` line 87](mod/hooks/register.tsx#L87)
- [`command.run`](../docs/DOLLAR_REFERENCE.md#ref-command-run) · [`mod/hooks/register.tsx` line 82](mod/hooks/register.tsx#L82)
- [`vcs.detect`](../docs/DOLLAR_REFERENCE.md#ref-vcs-detect) · [`mod/hooks/register.tsx` line 40](mod/hooks/register.tsx#L40)
- [`vcs.isolate`](../docs/DOLLAR_REFERENCE.md#ref-vcs-isolate) · [`mod/hooks/register.tsx` line 49](mod/hooks/register.tsx#L49)
- [`vcs.list`](../docs/DOLLAR_REFERENCE.md#ref-vcs-list) · [`mod/hooks/register.tsx` line 76](mod/hooks/register.tsx#L76)
- [`vcs.status`](../docs/DOLLAR_REFERENCE.md#ref-vcs-status) · [`mod/hooks/register.tsx` line 59](mod/hooks/register.tsx#L59)
- [`vcs.release`](../docs/DOLLAR_REFERENCE.md#ref-vcs-release) · [`mod/hooks/register.tsx` line 67](mod/hooks/register.tsx#L67)
- [`session.start`](../docs/DOLLAR_REFERENCE.md#ref-session-start) · [`mod/hooks/register.tsx` line 34](mod/hooks/register.tsx#L34)
- [`$.ui.invalidate`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-invalidate) · [`mod/hooks/register.tsx` line 105](mod/hooks/register.tsx#L105)
- [`$.ui.resolve`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-resolve) · [`mod/hooks/register.tsx` line 88](mod/hooks/register.tsx#L88)
- [`$.ui.open`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-open) · [`mod/hooks/register.tsx` line 83](mod/hooks/register.tsx#L83)
- [`$.command.register`](../docs/DOLLAR_REFERENCE.md#ref-dollar-command-register) · [`mod/hooks/register.tsx` line 35](mod/hooks/register.tsx#L35)
- [`$.fs.exists`](../docs/DOLLAR_REFERENCE.md#ref-dollar-fs-exists) · [`mod/hooks/register.tsx` line 50](mod/hooks/register.tsx#L50)
- [`$.process.run`](../docs/DOLLAR_REFERENCE.md#ref-dollar-process-run) · [`mod/hooks/register.tsx` line 9](mod/hooks/register.tsx#L9)
- [`$.vcs.list`](../docs/DOLLAR_REFERENCE.md#ref-dollar-vcs-list) · [`mod/hooks/register.tsx` line 90](mod/hooks/register.tsx#L90)
- [`$.vcs.status`](../docs/DOLLAR_REFERENCE.md#ref-dollar-vcs-status) · [`mod/hooks/register.tsx` line 95](mod/hooks/register.tsx#L95)
- [`Pane`](../docs/DOLLAR_REFERENCE.md#ref-pane) · [`mod/hooks/register.tsx` line 87](mod/hooks/register.tsx#L87)
- [`Box`](../docs/DOLLAR_REFERENCE.md#ref-box) · [`mod/hooks/register.tsx` line 100](mod/hooks/register.tsx#L100)
- [`Text`](../docs/DOLLAR_REFERENCE.md#ref-text) · [`mod/hooks/register.tsx` line 101](mod/hooks/register.tsx#L101)
- [`Button`](../docs/DOLLAR_REFERENCE.md#ref-button) · [`mod/hooks/register.tsx` line 105](mod/hooks/register.tsx#L105)

[← 23 The host](../23-host/) · [All demos](../README.md#demos) · [26 Classic hooks →](../26-classic-hooks/)
