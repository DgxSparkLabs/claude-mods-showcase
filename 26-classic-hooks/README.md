# 26 Classic hooks: "Every settings hook, live"

[← 25 Version control, any system](../25-version-control/) · [All demos](../README.md#demos) · [27 Session facts →](../27-session-facts/)

All 35 settings hook events, hooked from one mod and listed live as they fire.

## What you will see

The mod hooks all 35 classic events, one `on("classic.<Event>", ...)` line each. A band above the prompt lists each event as it fires, with the seconds since the first event, the event name and one or two of its fields. The header counts how many of the 35 kinds have fired so far. A scripted session makes 20 of them fire: a Read and a failing Bash command, a slash command with a shell line, a subagent in its own worktree, a settings file edited from outside, a watched file touched from outside, an interrupted turn, `/compact` and `/clear`. The header ends at "20 of 35 kinds fired". The other 15 are listed below with what triggers them.

![recording](recording.svg)

## What to look at

- The band header: `hook timeline: N of 35 kinds fired`. It grows as new kinds appear.
- The order inside one turn: `UserPromptSubmit`, then `PreToolUse`, `PostToolUse` (or `PostToolUseFailure` for the failing `cat`), then `PostToolBatch`, `MessageDisplay`, `Stop`.
- The events that come from outside the turn: `ConfigChange` and `FileChanged` show up when a second shell edits a file, with no prompt at all.
- `/compact` gives `PreCompact`, a `SubagentStop` (the summary writer), `SessionStart` with source `compact`, then `PostCompact`. `/clear` gives `SessionEnd` with reason `clear`, then `SessionStart`.

## Plain Claude Code vs with this mod

- Plain: a settings hook is a shell command per event, listed in `settings.json` with a matcher. It gets the event as JSON on stdin. Hooking 35 events means 35 entries and a script that reads JSON, and the output goes to a log file, not to the screen.
- With the mod: one function per event, in the same process as the screen. The hook gets `e` as an object, can return the same results as a settings hook, and can draw. Here it also keeps state and redraws a band, which a shell command cannot do.
- A mod hook sits in a chain. It calls `next(e)` and returns what comes back, so the other hooks still run. These hooks only watch.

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
    box rgba(76, 175, 80, 0.18) Plugin state
        participant S as 💾 Plugin state
    end
    box rgba(0, 188, 212, 0.18) Band
        participant B as 🖼️ Band above prompt
    end
    U->>CC: 1. you send a prompt
    CC->>M: 2. classic.UserPromptSubmit
    M->>S: 3. note adds a row - update
    M->>B: 4. redraw - $.ui.invalidate
    M-->>CC: 5. next e passes the event on unchanged
    CC->>M: 6. classic.PreToolUse and PostToolUse around the tool
    M->>S: 7. one more row each
    CC->>M: 8. classic.Stop when the answer ends
    M->>S: 9. one more row
    B->>S: 10. ui.render reads the last nine rows - read
    B-->>U: 11. the timeline is on screen
    U->>CC: 12. you press Esc or type slash compact
    CC->>M: 13. classic.Interrupt or PreCompact and PostCompact
    M->>S: 14. rows again, the header counts the kinds
```

<details>
<summary>Step by step</summary>

1. You send a prompt. Later steps repeat for every event, not only this one.
2. Claude Code runs the chain of [`classic.UserPromptSubmit`](../docs/DOLLAR_REFERENCE.md#ref-classic-userpromptsubmit) hooks. The mod's hook is one of them. [`classic.UserPromptSubmit`](../docs/DOLLAR_REFERENCE.md#ref-classic-userpromptsubmit)
3. The hook calls the top-level function `note`. It pushes a row (seconds since the first event, name, short text) and writes the last nine rows and the set of kinds into a plugin state atom with `update`.
4. `note` asks the band to draw again. [`$.ui.invalidate`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-invalidate)
5. The hook returns `next(e)`. The event goes on to the other hooks and to Claude Code, exactly as it came.
6. Tool events come the same way: [`classic.PreToolUse`](../docs/DOLLAR_REFERENCE.md#ref-classic-pretooluse) before the tool, [`classic.PostToolUse`](../docs/DOLLAR_REFERENCE.md#ref-classic-posttooluse) or [`classic.PostToolUseFailure`](../docs/DOLLAR_REFERENCE.md#ref-classic-posttoolusefailure) after it.
7. Each hook adds its row.
8. When the answer ends, [`classic.Stop`](../docs/DOLLAR_REFERENCE.md#ref-classic-stop) fires. Between them [`classic.MessageDisplay`](../docs/DOLLAR_REFERENCE.md#ref-classic-messagedisplay) fires per message.
9. Same: one more row.
10. The band is an [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) hook on [`AbovePrompt`](../docs/DOLLAR_REFERENCE.md#ref-aboveprompt). It reads the atom, and draws a header and the rows. [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render)
11. You see the new row at once.
12. Esc during a turn, or `/compact`, `/clear`, or a file edited from outside, starts other events.
13. These reach the same kind of hook: [`classic.Interrupt`](../docs/DOLLAR_REFERENCE.md#ref-classic-interrupt), [`classic.PreCompact`](../docs/DOLLAR_REFERENCE.md#ref-classic-precompact), [`classic.PostCompact`](../docs/DOLLAR_REFERENCE.md#ref-classic-postcompact), [`classic.SessionEnd`](../docs/DOLLAR_REFERENCE.md#ref-classic-sessionend), [`classic.ConfigChange`](../docs/DOLLAR_REFERENCE.md#ref-classic-configchange), [`classic.FileChanged`](../docs/DOLLAR_REFERENCE.md#ref-classic-filechanged).
14. The header counts the distinct names: "N of 35 kinds fired".

</details>

The mod never decides anything here. Every hook records the event and passes it on. Claude Code runs the classic hooks in its own code, so each one reaches a mod hook as a function call with the event as an object. One exception: the `SessionStart` hook also returns `watchPaths`, so that `FileChanged` has a file to watch.

## How it works

The 35 events, in the order of the type file. "Fired" means the name appeared in the band in the recording. The line link goes to the hook in `mod/hooks/register.tsx`.

| Event | Fired in the recording | What triggers it | Hook |
|---|---|---|---|
| [`classic.PreToolUse`](../docs/DOLLAR_REFERENCE.md#ref-classic-pretooluse) | yes | Before each tool call (Read, Bash, Agent, EnterWorktree). | [line 24](mod/hooks/register.tsx#L24) |
| [`classic.PostToolUse`](../docs/DOLLAR_REFERENCE.md#ref-classic-posttooluse) | yes | After a tool call that worked. | [line 25](mod/hooks/register.tsx#L25) |
| [`classic.PostToolUseFailure`](../docs/DOLLAR_REFERENCE.md#ref-classic-posttoolusefailure) | yes | After a tool call that failed: `cat missing.txt` exits with 1. | [line 26](mod/hooks/register.tsx#L26) |
| [`classic.PostToolBatch`](../docs/DOLLAR_REFERENCE.md#ref-classic-posttoolbatch) | yes | After a batch of tool calls ends, before the model is asked again. | [line 27](mod/hooks/register.tsx#L27) |
| [`classic.PermissionDenied`](../docs/DOLLAR_REFERENCE.md#ref-classic-permissiondenied) | no | The auto-mode classifier refuses a tool call. Not scripted: the recording runs in auto mode and nothing was refused. | [line 28](mod/hooks/register.tsx#L28) |
| [`classic.Notification`](../docs/DOLLAR_REFERENCE.md#ref-classic-notification) | no | Claude Code raises a notification, for example a permission prompt that waits for you. Not scripted: no prompt appeared. | [line 29](mod/hooks/register.tsx#L29) |
| [`classic.UserPromptSubmit`](../docs/DOLLAR_REFERENCE.md#ref-classic-userpromptsubmit) | yes | You send a prompt (also when a subagent hands back its report). | [line 30](mod/hooks/register.tsx#L30) |
| [`classic.UserPromptExpansion`](../docs/DOLLAR_REFERENCE.md#ref-classic-userpromptexpansion) | yes | A slash command expands into a prompt: `/hello`, a command file in the seed folder. | [line 31](mod/hooks/register.tsx#L31) |
| [`classic.SessionStart`](../docs/DOLLAR_REFERENCE.md#ref-classic-sessionstart) | yes | The session starts, again after `/compact` and `/clear`. This hook also returns `watchPaths` (see below). | [line 32](mod/hooks/register.tsx#L32) |
| [`classic.SessionEnd`](../docs/DOLLAR_REFERENCE.md#ref-classic-sessionend) | yes | The session ends: `/clear` ends the old one (reason `clear`). | [line 33](mod/hooks/register.tsx#L33) |
| [`classic.Stop`](../docs/DOLLAR_REFERENCE.md#ref-classic-stop) | yes | The model finishes its answer. | [line 34](mod/hooks/register.tsx#L34) |
| [`classic.StopFailure`](../docs/DOLLAR_REFERENCE.md#ref-classic-stopfailure) | no | The turn ends on an API error. Not scripted. | [line 35](mod/hooks/register.tsx#L35) |
| [`classic.Interrupt`](../docs/DOLLAR_REFERENCE.md#ref-classic-interrupt) | yes | You press Esc during a turn: the recording interrupts a long story. | [line 36](mod/hooks/register.tsx#L36) |
| [`classic.SubagentStart`](../docs/DOLLAR_REFERENCE.md#ref-classic-subagentstart) | yes | The Agent tool starts a subagent. | [line 37](mod/hooks/register.tsx#L37) |
| [`classic.SubagentStop`](../docs/DOLLAR_REFERENCE.md#ref-classic-subagentstop) | yes | A subagent ends, also the one that writes the compact summary. | [line 38](mod/hooks/register.tsx#L38) |
| [`classic.PreCompact`](../docs/DOLLAR_REFERENCE.md#ref-classic-precompact) | yes | Before `/compact` summarizes the conversation. | [line 39](mod/hooks/register.tsx#L39) |
| [`classic.PostCompact`](../docs/DOLLAR_REFERENCE.md#ref-classic-postcompact) | yes | After the summary is made. | [line 40](mod/hooks/register.tsx#L40) |
| [`classic.PreModelSwitch`](../docs/DOLLAR_REFERENCE.md#ref-classic-premodelswitch) | no | You change the model with `/model`. Not scripted: `/model` can write your user settings, and the recording must not. | [line 41](mod/hooks/register.tsx#L41) |
| [`classic.PostModelSwitch`](../docs/DOLLAR_REFERENCE.md#ref-classic-postmodelswitch) | no | Right after that switch. Not scripted, same reason. | [line 42](mod/hooks/register.tsx#L42) |
| [`classic.PermissionRequest`](../docs/DOLLAR_REFERENCE.md#ref-classic-permissionrequest) | no | A permission dialog opens. Not scripted: in auto mode no dialog opened. | [line 43](mod/hooks/register.tsx#L43) |
| [`classic.Setup`](../docs/DOLLAR_REFERENCE.md#ref-classic-setup) | no | `claude --init` or `--maintenance` starts. Not scripted. | [line 44](mod/hooks/register.tsx#L44) |
| [`classic.TeammateIdle`](../docs/DOLLAR_REFERENCE.md#ref-classic-teammateidle) | no | A teammate in an agent team goes idle. Needs agent teams; not scripted. | [line 45](mod/hooks/register.tsx#L45) |
| [`classic.TaskCreated`](../docs/DOLLAR_REFERENCE.md#ref-classic-taskcreated) | no | A task is created in an agent team. Not scripted. | [line 46](mod/hooks/register.tsx#L46) |
| [`classic.TaskCompleted`](../docs/DOLLAR_REFERENCE.md#ref-classic-taskcompleted) | no | A task in an agent team is completed. Not scripted. | [line 47](mod/hooks/register.tsx#L47) |
| [`classic.Elicitation`](../docs/DOLLAR_REFERENCE.md#ref-classic-elicitation) | no | An MCP server asks you for input. Needs such a server; not scripted. | [line 48](mod/hooks/register.tsx#L48) |
| [`classic.ElicitationResult`](../docs/DOLLAR_REFERENCE.md#ref-classic-elicitationresult) | no | You answer that request. Not scripted. | [line 49](mod/hooks/register.tsx#L49) |
| [`classic.ConfigChange`](../docs/DOLLAR_REFERENCE.md#ref-classic-configchange) | yes | A settings file changes while the session runs: the recording edits the folder's `.claude/settings.json` from a second shell. | [line 50](mod/hooks/register.tsx#L50) |
| [`classic.InstructionsLoaded`](../docs/DOLLAR_REFERENCE.md#ref-classic-instructionsloaded) | yes | `CLAUDE.md` is read into the context at session start. | [line 51](mod/hooks/register.tsx#L51) |
| [`classic.WorktreeCreate`](../docs/DOLLAR_REFERENCE.md#ref-classic-worktreecreate) | yes | A worktree is made: the subagent started with `isolation: "worktree"`, and `EnterWorktree`. | [line 52](mod/hooks/register.tsx#L52) |
| [`classic.WorktreeRemove`](../docs/DOLLAR_REFERENCE.md#ref-classic-worktreeremove) | no | A worktree is removed. Expected after the subagent or `ExitWorktree`, but it did not fire in the recording. | [line 53](mod/hooks/register.tsx#L53) |
| [`classic.CwdChanged`](../docs/DOLLAR_REFERENCE.md#ref-classic-cwdchanged) | no | The working folder changes. Expected after `cd sub`, but it did not fire in the recording. | [line 54](mod/hooks/register.tsx#L54) |
| [`classic.FileChanged`](../docs/DOLLAR_REFERENCE.md#ref-classic-filechanged) | yes | A watched file changes: the SessionStart hook watches `watched.txt`, the recording appends a line from a second shell. | [line 55](mod/hooks/register.tsx#L55) |
| [`classic.DirectoryAdded`](../docs/DOLLAR_REFERENCE.md#ref-classic-directoryadded) | no | `/add-dir` adds a folder. Tried in the recording; the trust dialog ended in "Did not add", so it never fired. | [line 56](mod/hooks/register.tsx#L56) |
| [`classic.MessageDisplay`](../docs/DOLLAR_REFERENCE.md#ref-classic-messagedisplay) | yes | An assistant message is shown on screen. | [line 57](mod/hooks/register.tsx#L57) |
| [`classic.PreSkillShellCommand`](../docs/DOLLAR_REFERENCE.md#ref-classic-preskillshellcommand) | yes | A command file runs a shell line: `/hello` has the line ``!`ls` ``. | [line 58](mod/hooks/register.tsx#L58) |

Events not triggered in the recording, with the line that hooks each of them (every one is a function with `$`, `e`, `next`):

```tsx
on('classic.PermissionDenied', async ($, e, next) => { await note($, 'PermissionDenied', short(`${e.tool_name}: ${e.reason}`)); return next(e) })
on('classic.Notification', async ($, e, next) => { await note($, 'Notification', short(`${e.notification_type}: ${e.message}`)); return next(e) })
on('classic.StopFailure', async ($, e, next) => { await note($, 'StopFailure', short(`${e.error}`)); return next(e) })
on('classic.PreModelSwitch', async ($, e, next) => { await note($, 'PreModelSwitch', short(`${e.from_model} to ${e.to_model}`)); return next(e) })
on('classic.PostModelSwitch', async ($, e, next) => { await note($, 'PostModelSwitch', short(`${e.from_model} to ${e.to_model}`)); return next(e) })
on('classic.PermissionRequest', async ($, e, next) => { await note($, 'PermissionRequest', short(`${e.tool_name} ${short(base((e.tool_input as any)?.file_path), 24)}`)); return next(e) })
on('classic.Setup', async ($, e, next) => { await note($, 'Setup', short(`trigger ${e.trigger}`)); return next(e) })
on('classic.TeammateIdle', async ($, e, next) => { await note($, 'TeammateIdle', short(`${e.teammate_name} in ${e.team_name}`)); return next(e) })
on('classic.TaskCreated', async ($, e, next) => { await note($, 'TaskCreated', short(e.task_subject)); return next(e) })
on('classic.TaskCompleted', async ($, e, next) => { await note($, 'TaskCompleted', short(e.task_subject)); return next(e) })
on('classic.Elicitation', async ($, e, next) => { await note($, 'Elicitation', short(`${e.mcp_server_name}: ${e.message}`)); return next(e) })
on('classic.ElicitationResult', async ($, e, next) => { await note($, 'ElicitationResult', short(`${e.mcp_server_name}: ${e.action}`)); return next(e) })
on('classic.WorktreeRemove', async ($, e, next) => { await note($, 'WorktreeRemove', short(base(e.worktree_path))); return next(e) })
on('classic.CwdChanged', async ($, e, next) => { await note($, 'CwdChanged', short(`${base(e.old_cwd)} to ${base(e.new_cwd)}`)); return next(e) })
on('classic.DirectoryAdded', async ($, e, next) => { await note($, 'DirectoryAdded', short(`${e.directory} (${e.source})`)); return next(e) })
```

Every hook has the same shape. Only the field it shows differs:

```tsx
async function note($: any, name: string, text: string): Promise<void> {
  seen.add(name)
  buf.push({ t: Math.round((Date.now() - t0) / 1000), name, note: text })
  await update($, tl, () => ({ rows: buf.slice(-9), kinds: [...seen] }))
  $.ui.invalidate('ui.render')
}
// in register:
on('classic.PostToolUse', async ($, e, next) => { await note($, 'PostToolUse', short(tool(e))); return next(e) })
```

## Try it

```
claude --plugin-dir ./26-classic-hooks/mod
```

Send a prompt that uses a tool, press Esc during a long answer, type `/compact`, or edit a file from another shell. The band appears with the first event.

## Limits

- 15 of the 35 events did not fire in the recording (listed above, with what triggers them). Two of them were expected: `CwdChanged` after `cd sub`, and `WorktreeRemove` after the subagent and `ExitWorktree`. They did not fire in this version.
- `SessionEnd` with reason `other` fires at the very end when the session closes, but the band can no longer draw it.
- The band keeps the last nine rows. The header keeps counting.
- The recording runs in auto mode, so no permission dialog appears.

## Recorded on

Claude Code 2.1.336, model Haiku, terminal 110x44. To record again: `python3 runner/record.py 26-classic-hooks --rows 44`.

## Interfaces used

Generated by `python3 tools/crosslink.py`. Each item: its full entry in the `$` reference, then the line in this demo that uses it.

- [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) · [`mod/hooks/register.tsx` line 20](mod/hooks/register.tsx#L20)
- [`classic.PreToolUse`](../docs/DOLLAR_REFERENCE.md#ref-classic-pretooluse) · [`mod/hooks/register.tsx` line 24](mod/hooks/register.tsx#L24)
- [`classic.PostToolUse`](../docs/DOLLAR_REFERENCE.md#ref-classic-posttooluse) · [`mod/hooks/register.tsx` line 25](mod/hooks/register.tsx#L25)
- [`classic.PostToolUseFailure`](../docs/DOLLAR_REFERENCE.md#ref-classic-posttoolusefailure) · [`mod/hooks/register.tsx` line 26](mod/hooks/register.tsx#L26)
- [`classic.PostToolBatch`](../docs/DOLLAR_REFERENCE.md#ref-classic-posttoolbatch) · [`mod/hooks/register.tsx` line 27](mod/hooks/register.tsx#L27)
- [`classic.PermissionDenied`](../docs/DOLLAR_REFERENCE.md#ref-classic-permissiondenied) · [`mod/hooks/register.tsx` line 28](mod/hooks/register.tsx#L28)
- [`classic.Notification`](../docs/DOLLAR_REFERENCE.md#ref-classic-notification) · [`mod/hooks/register.tsx` line 29](mod/hooks/register.tsx#L29)
- [`classic.UserPromptSubmit`](../docs/DOLLAR_REFERENCE.md#ref-classic-userpromptsubmit) · [`mod/hooks/register.tsx` line 30](mod/hooks/register.tsx#L30)
- [`classic.UserPromptExpansion`](../docs/DOLLAR_REFERENCE.md#ref-classic-userpromptexpansion) · [`mod/hooks/register.tsx` line 31](mod/hooks/register.tsx#L31)
- [`classic.SessionStart`](../docs/DOLLAR_REFERENCE.md#ref-classic-sessionstart) · [`mod/hooks/register.tsx` line 32](mod/hooks/register.tsx#L32)
- [`classic.SessionEnd`](../docs/DOLLAR_REFERENCE.md#ref-classic-sessionend) · [`mod/hooks/register.tsx` line 33](mod/hooks/register.tsx#L33)
- [`classic.Stop`](../docs/DOLLAR_REFERENCE.md#ref-classic-stop) · [`mod/hooks/register.tsx` line 34](mod/hooks/register.tsx#L34)
- [`classic.StopFailure`](../docs/DOLLAR_REFERENCE.md#ref-classic-stopfailure) · [`mod/hooks/register.tsx` line 35](mod/hooks/register.tsx#L35)
- [`classic.Interrupt`](../docs/DOLLAR_REFERENCE.md#ref-classic-interrupt) · [`mod/hooks/register.tsx` line 36](mod/hooks/register.tsx#L36)
- [`classic.SubagentStart`](../docs/DOLLAR_REFERENCE.md#ref-classic-subagentstart) · [`mod/hooks/register.tsx` line 37](mod/hooks/register.tsx#L37)
- [`classic.SubagentStop`](../docs/DOLLAR_REFERENCE.md#ref-classic-subagentstop) · [`mod/hooks/register.tsx` line 38](mod/hooks/register.tsx#L38)
- [`classic.PreCompact`](../docs/DOLLAR_REFERENCE.md#ref-classic-precompact) · [`mod/hooks/register.tsx` line 39](mod/hooks/register.tsx#L39)
- [`classic.PostCompact`](../docs/DOLLAR_REFERENCE.md#ref-classic-postcompact) · [`mod/hooks/register.tsx` line 40](mod/hooks/register.tsx#L40)
- [`classic.PreModelSwitch`](../docs/DOLLAR_REFERENCE.md#ref-classic-premodelswitch) · [`mod/hooks/register.tsx` line 41](mod/hooks/register.tsx#L41)
- [`classic.PostModelSwitch`](../docs/DOLLAR_REFERENCE.md#ref-classic-postmodelswitch) · [`mod/hooks/register.tsx` line 42](mod/hooks/register.tsx#L42)
- [`classic.PermissionRequest`](../docs/DOLLAR_REFERENCE.md#ref-classic-permissionrequest) · [`mod/hooks/register.tsx` line 43](mod/hooks/register.tsx#L43)
- [`classic.Setup`](../docs/DOLLAR_REFERENCE.md#ref-classic-setup) · [`mod/hooks/register.tsx` line 44](mod/hooks/register.tsx#L44)
- [`classic.TeammateIdle`](../docs/DOLLAR_REFERENCE.md#ref-classic-teammateidle) · [`mod/hooks/register.tsx` line 45](mod/hooks/register.tsx#L45)
- [`classic.TaskCreated`](../docs/DOLLAR_REFERENCE.md#ref-classic-taskcreated) · [`mod/hooks/register.tsx` line 46](mod/hooks/register.tsx#L46)
- [`classic.TaskCompleted`](../docs/DOLLAR_REFERENCE.md#ref-classic-taskcompleted) · [`mod/hooks/register.tsx` line 47](mod/hooks/register.tsx#L47)
- [`classic.Elicitation`](../docs/DOLLAR_REFERENCE.md#ref-classic-elicitation) · [`mod/hooks/register.tsx` line 48](mod/hooks/register.tsx#L48)
- [`classic.ElicitationResult`](../docs/DOLLAR_REFERENCE.md#ref-classic-elicitationresult) · [`mod/hooks/register.tsx` line 49](mod/hooks/register.tsx#L49)
- [`classic.ConfigChange`](../docs/DOLLAR_REFERENCE.md#ref-classic-configchange) · [`mod/hooks/register.tsx` line 50](mod/hooks/register.tsx#L50)
- [`classic.InstructionsLoaded`](../docs/DOLLAR_REFERENCE.md#ref-classic-instructionsloaded) · [`mod/hooks/register.tsx` line 51](mod/hooks/register.tsx#L51)
- [`classic.WorktreeCreate`](../docs/DOLLAR_REFERENCE.md#ref-classic-worktreecreate) · [`mod/hooks/register.tsx` line 52](mod/hooks/register.tsx#L52)
- [`classic.WorktreeRemove`](../docs/DOLLAR_REFERENCE.md#ref-classic-worktreeremove) · [`mod/hooks/register.tsx` line 53](mod/hooks/register.tsx#L53)
- [`classic.CwdChanged`](../docs/DOLLAR_REFERENCE.md#ref-classic-cwdchanged) · [`mod/hooks/register.tsx` line 54](mod/hooks/register.tsx#L54)
- [`classic.FileChanged`](../docs/DOLLAR_REFERENCE.md#ref-classic-filechanged) · [`mod/hooks/register.tsx` line 55](mod/hooks/register.tsx#L55)
- [`classic.DirectoryAdded`](../docs/DOLLAR_REFERENCE.md#ref-classic-directoryadded) · [`mod/hooks/register.tsx` line 56](mod/hooks/register.tsx#L56)
- [`classic.MessageDisplay`](../docs/DOLLAR_REFERENCE.md#ref-classic-messagedisplay) · [`mod/hooks/register.tsx` line 57](mod/hooks/register.tsx#L57)
- [`classic.PreSkillShellCommand`](../docs/DOLLAR_REFERENCE.md#ref-classic-preskillshellcommand) · [`mod/hooks/register.tsx` line 58](mod/hooks/register.tsx#L58)
- [`$.ui.invalidate`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-invalidate) · [`mod/hooks/register.tsx` line 20](mod/hooks/register.tsx#L20)
- [`$.ui.resolve`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-resolve) · [`mod/hooks/register.tsx` line 64](mod/hooks/register.tsx#L64)
- [`AbovePrompt`](../docs/DOLLAR_REFERENCE.md#ref-aboveprompt) · [`mod/hooks/register.tsx` line 61](mod/hooks/register.tsx#L61)
- [`Box`](../docs/DOLLAR_REFERENCE.md#ref-box) · [`mod/hooks/register.tsx` line 66](mod/hooks/register.tsx#L66)
- [`Text`](../docs/DOLLAR_REFERENCE.md#ref-text) · [`mod/hooks/register.tsx` line 67](mod/hooks/register.tsx#L67)

[← 25 Version control, any system](../25-version-control/) · [All demos](../README.md#demos) · [27 Session facts →](../27-session-facts/)
