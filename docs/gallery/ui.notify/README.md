# ui.notify

Not shown in a terminal recording: the notification goes to the terminal emulator or the operating system, and nothing is drawn in the terminal text that a recording captures.

Raises a native notification through the person's own notification channel (the iTerm2, kitty or Ghostty notification sequence, or the terminal bell; on a host app, its own notification). `title`, `delayMs` and `untilBack` shape it. It resolves `{ isSent, channel }` or `{ isSent: false, reason }`.

Key code:

```tsx
const sent = await $.ui.notify('tests passed', { title: 'CI' })
// sent = { isSent: true, channel: 'kitty' }  or  { isSent: false, reason: 'no-channel' }
```
