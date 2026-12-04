# 14 Telling the person: "What are you waiting on?"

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

Known limits:

- A permission dialog hides the status line and the bar toasts. So the wait is also written to the transcript with `$.ui.log` every 10 seconds.
- The OS notification is not checked. tmux has no channel, and `$.ui.notify` returns `no-channel`.
- The context toast fires every 2 points, because a 1000k window never nears a high level.
- The seed sets `defaultMode` to `default`, so the permission dialog opens.

## Behind the scenes

```mermaid
sequenceDiagram
    actor You
    participant CC as Claude Code
    participant Mod as The mod hooks
    participant Screen
    participant OS as Desktop
    Note over Mod: session.start
    Mod->>CC: $.clock.every 1000 tick
    CC->>Mod: session.state busy
    Mod-->>Screen: $.ui.status working
    CC->>Mod: session.state waiting
    Mod->>Mod: note reason and start time
    loop every second
        Mod-->>Screen: $.ui.status and StatusLine
        Mod-->>Screen: $.ui.log every 10 s
    end
    opt waiting 30 s
        Mod->>OS: $.ui.notify
        Mod-->>Screen: $.ui.toast
    end
    You->>CC: answer
    CC->>Mod: session.state busy
    opt notification was sent
        Mod->>OS: $.ui.cancelNotify
        Mod-->>Screen: $.ui.toast taken back
    end
    CC->>Mod: session.measure
    Mod-->>Screen: toast each 2 points of context
```

The mod keeps a tiny state machine fed by `session.state` and a one-second timer that redraws it. The timer, not an event, decides when 30 seconds have passed. The same line goes to three places: the pinned status, the `StatusLine` row, and the log. The notification is raised once and taken back when you answer.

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

`tick` is a top-level function, because functions that take `$` must be.

## Try it

```
claude --plugin-dir ./14-telling-the-person/mod
```

Ask Claude to run `make deploy-dry` in a copy of `seed/`. Leave the dialog open for 30 seconds.

## Recorded on

Claude Code 2.1.336, model haiku, 110x32 terminal, by `python3 runner/record.py 14-telling-the-person`.
