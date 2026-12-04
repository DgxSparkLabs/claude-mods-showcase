# 14 Telling the person: "It tells you when it waits"

[← 13 The chrome](../13-chrome/) · [All demos](../README.md#demos) · [15 Pixels in a terminal →](../15-pixels/)

Status line, toasts, OS notifications and dialog notices.

## What you will see

You ask Claude to run `make deploy-dry`. A permission dialog opens and the recording waits 40 seconds. The status line first reads `✓ idle, nothing is waiting on you`, then `● working, 0:00`. While the dialog is open, the transcript gets a line every 10 seconds: `still waiting on you: permission prompt, 0:10`, then `0:20`, then `0:30`. At 30 seconds the mod tries to send a desktop notification and logs `notify after 0:30: not sent (no-channel)`. A toast says `Desktop notification raised (still waiting)`. You press 1. A toast says `You answered: notification taken back`, and the command runs.

![recording](recording.svg)

## What to look at

- The pinned line `✓ idle, nothing is waiting on you` before the prompt.
- The dialog "Do you want to proceed?" and, under it, the lines `still waiting on you: permission prompt, 0:10`, `0:20` and `0:30`.
- The line `notify after 0:30: not sent (no-channel)`.
- The toast `You answered: notification taken back` after the key press.
- The toast `Context use passed 2% (3% of 1000k)`.
- The end: `Output of make deploy-dry` and `deploy (dry run): 3 services would restart`.

## Plain Claude Code vs with this mod

- Plain: a status line is a shell command that runs on a timer. It does not know the session waits on you.
- With the mod: the status line follows the session state at once. It says what the session waits on and for how long. It can use other channels, and it takes a notification back when you answer.

## Behind the scenes

How to read this: time runs top to bottom. Each coloured column is one actor. Arrows are messages; the step numbers match the list below.

```mermaid
sequenceDiagram
    box rgba(233, 30, 99, 0.18) You
        participant You as 👤 You
    end
    box rgba(33, 150, 243, 0.18) Claude Code
        participant CC as 🖥️ Claude Code
    end
    box rgba(255, 152, 0, 0.18) The mod
        participant Mod as 🔌 The mod
    end
    box rgba(0, 188, 212, 0.18) Screen and desktop
        participant Screen as 🖼️ Screen
        participant OS as 🖼️ Desktop
    end
    Mod->>CC: 1. start a one-second timer - $.clock.every
    CC->>Mod: 2. Claude Code is working - session.state
    Mod-->>Screen: 3. status line says working
    CC->>Mod: 4. Claude Code waits for you - session.state
    Note over Mod: The mod keeps the reason and the start time
    Mod-->>Screen: 5. every second the line shows the wait - $.ui.status
    Mod-->>Screen: 6. every 10 seconds a log line - $.ui.log
    Note over Mod: The timer, not an event, decides when 30 seconds have passed
    Mod->>OS: 7. after 30 seconds a desktop notification - $.ui.notify
    Mod-->>Screen: 8. a toast says it was raised - $.ui.toast
    You->>CC: 9. you answer
    CC->>Mod: 10. Claude Code is working again - session.state
    Mod->>OS: 11. take the notification back - $.ui.cancelNotify
    Mod-->>Screen: 12. a toast says it was taken back
    CC->>Mod: 13. context use was measured - session.measure
    Mod-->>Screen: 14. a toast at each 2 percent step
```

<details>
<summary>Step by step</summary>

1. When the session opens, the mod asks for a timer that fires every second. [`$.clock.every`](../docs/DOLLAR_REFERENCE.md#ref-dollar-clock-every) ([reference](../docs/DOLLAR_REFERENCE.md#noun-clock))
2. Claude Code tells the mod its state changed to busy. [`session.state`](../docs/DOLLAR_REFERENCE.md#ref-session-state) ([reference](../docs/DOLLAR_REFERENCE.md#event-group-session))
3. The mod shows "working" with a clock in the pinned status line. [`$.ui.status`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-status) ([reference](../docs/DOLLAR_REFERENCE.md#noun-ui))
4. Claude Code tells the mod it waits for you, for example for a permission. The mod keeps the reason and the time.
5. Each second the mod redraws the line "waiting on you: reason, time". It also draws the [`StatusLine`](../docs/DOLLAR_REFERENCE.md#ref-statusline) row, which stays visible under a permission dialog. [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) ([StatusLine](../docs/DOLLAR_REFERENCE.md#render-site-statusline))
6. Every 10 seconds the mod writes a log line in the transcript. [`$.ui.log`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-log) ([reference](../docs/DOLLAR_REFERENCE.md#noun-ui))
7. After 30 seconds of waiting, the mod raises a desktop notification, once. [`$.ui.notify`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-notify) ([reference](../docs/DOLLAR_REFERENCE.md#noun-ui))
8. A toast on the screen says the notification was raised. [`$.ui.toast`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-toast) ([reference](../docs/DOLLAR_REFERENCE.md#noun-ui))
9. You answer the question.
10. Claude Code tells the mod it is busy again. [`session.state`](../docs/DOLLAR_REFERENCE.md#ref-session-state)
11. The mod removes the desktop notification, because it is no longer needed. [`$.ui.cancelNotify`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-cancelnotify) ([reference](../docs/DOLLAR_REFERENCE.md#noun-ui))
12. A toast says "notification taken back".
13. Claude Code measures how full the context is. [`session.measure`](../docs/DOLLAR_REFERENCE.md#ref-session-measure) ([reference](../docs/DOLLAR_REFERENCE.md#event-group-session))
14. Each time the use passes another 2 points, the mod shows a toast.

</details>

What the mod creates: nothing new to type. It adds a status line, log lines, toasts and one desktop notification, all about the same fact: Claude is waiting on you.

The mod keeps a tiny state, busy, waiting or idle, and a one-second timer that redraws it. The same line goes to three places: the pinned status, the [`StatusLine`](../docs/DOLLAR_REFERENCE.md#ref-statusline) row, and the log. The notification is raised once and taken back when you answer.

## How it works

- Event [`session.start`](../docs/DOLLAR_REFERENCE.md#event-group-session): starts a one-second timer.
- Event [`session.state`](../docs/DOLLAR_REFERENCE.md#event-group-session): records `idle`, `busy` or `waiting`, and the reason. It cancels the notification when you answer.
- Event [`session.measure`](../docs/DOLLAR_REFERENCE.md#event-group-session): shows a toast each time context use passes another 2 points.
- Event [`ui.render`](../docs/DOLLAR_REFERENCE.md#event-group-ui) for [`StatusLine`](../docs/DOLLAR_REFERENCE.md#render-site-statusline): draws the line. This row stays on screen where a pinned status is covered.
- Call [`$.clock.every`](../docs/DOLLAR_REFERENCE.md#noun-clock): runs `tick` each second.
- Call [`$.ui.status`](../docs/DOLLAR_REFERENCE.md#noun-ui), [`$.ui.log`](../docs/DOLLAR_REFERENCE.md#noun-ui) and [`$.ui.toast`](../docs/DOLLAR_REFERENCE.md#noun-ui): the line, the log lines and the toasts.
- Call [`$.ui.notify`](../docs/DOLLAR_REFERENCE.md#noun-ui) and [`$.ui.cancelNotify`](../docs/DOLLAR_REFERENCE.md#noun-ui): raise and take back the notification.

Key lines in `mod/hooks/register.tsx`:

```tsx
const r = await $.ui.notify(`Claude is waiting on you: ${reason}`, { title: 'waiting', key: NOTE_KEY })
$.ui.log(`notify after ${clock(ms)}: ${r.isSent ? 'sent' : 'not sent (' + r.reason + ')'}`)
```

```tsx
if (was === 'waiting' && state !== 'waiting' && notified) {
  await $.ui.cancelNotify(NOTE_KEY)
```

`tick` takes `$`. The API needs such a helper at the top level of the module, outside the hooks.

## Try it

```
claude --plugin-dir ./14-telling-the-person/mod
```

Ask Claude to run `make deploy-dry` in a copy of `seed/`. Leave the dialog open for 30 seconds.

## Limits

- A permission dialog hides the status line and the bar toasts. So the wait is also written to the transcript with [`$.ui.log`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-log) every 10 seconds.
- The OS notification is not checked. tmux has no channel, and [`$.ui.notify`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-notify) returns `no-channel`.
- The context toast fires every 2 points, because a 1000k window never nears a high level.
- The seed sets `defaultMode` to `default`, so the permission dialog opens.

## Recorded on

Claude Code 2.1.336, model Haiku, terminal 110x32. To record again: `python3 runner/record.py 14-telling-the-person`.

## Interfaces used

Generated by `python3 tools/crosslink.py`. Each item: its full entry in the `$` reference, then the line in this demo that uses it.

- [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) · [`mod/hooks/register.tsx` line 28](mod/hooks/register.tsx#L28)
- [`session.start`](../docs/DOLLAR_REFERENCE.md#ref-session-start) · [`mod/hooks/register.tsx` line 47](mod/hooks/register.tsx#L47)
- [`session.measure`](../docs/DOLLAR_REFERENCE.md#ref-session-measure) · [`mod/hooks/register.tsx` line 76](mod/hooks/register.tsx#L76)
- [`session.state`](../docs/DOLLAR_REFERENCE.md#ref-session-state) · [`mod/hooks/register.tsx` line 59](mod/hooks/register.tsx#L59)
- [`$.ui.invalidate`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-invalidate) · [`mod/hooks/register.tsx` line 28](mod/hooks/register.tsx#L28)
- [`$.ui.resolve`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-resolve) · [`mod/hooks/register.tsx` line 54](mod/hooks/register.tsx#L54)
- [`$.ui.log`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-log) · [`mod/hooks/register.tsx` line 33](mod/hooks/register.tsx#L33)
- [`$.ui.toast`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-toast) · [`mod/hooks/register.tsx` line 39](mod/hooks/register.tsx#L39)
- [`$.ui.notify`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-notify) · [`mod/hooks/register.tsx` line 37](mod/hooks/register.tsx#L37)
- [`$.ui.cancelNotify`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-cancelnotify) · [`mod/hooks/register.tsx` line 65](mod/hooks/register.tsx#L65)
- [`$.ui.status`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-status) · [`mod/hooks/register.tsx` line 34](mod/hooks/register.tsx#L34)
- [`$.clock.every`](../docs/DOLLAR_REFERENCE.md#ref-dollar-clock-every) · [`mod/hooks/register.tsx` line 48](mod/hooks/register.tsx#L48)
- [`StatusLine`](../docs/DOLLAR_REFERENCE.md#ref-statusline) · [`mod/hooks/register.tsx` line 53](mod/hooks/register.tsx#L53)
- [`Box`](../docs/DOLLAR_REFERENCE.md#ref-box) · [`mod/hooks/register.tsx` line 56](mod/hooks/register.tsx#L56)
- [`Text`](../docs/DOLLAR_REFERENCE.md#ref-text) · [`mod/hooks/register.tsx` line 56](mod/hooks/register.tsx#L56)

[← 13 The chrome](../13-chrome/) · [All demos](../README.md#demos) · [15 Pixels in a terminal →](../15-pixels/)
