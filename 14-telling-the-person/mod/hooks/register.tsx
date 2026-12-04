import type { Register } from 'claude-code'

const NOTIFY_AFTER_MS = 30000
const NOTE_KEY = 'waiting-on-you'
// Plain module variables: one session, one line to keep.
let since = 0
let state = 'idle'
let reason = ''
let notified = false
let level = 0
let lastLog = 0

function clock(ms: number): string {
  const s = Math.floor(ms / 1000)
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`
}

// The one line, shared by the pinned status and the StatusLine row.
function line(): string {
  const ms = Date.now() - since
  if (state === 'waiting') return `▲ waiting on you: ${reason}, ${clock(ms)}${notified ? '  (desktop notification sent)' : ''}`
  if (state === 'busy') return `● working, ${clock(ms)}`
  return '✓ idle, nothing is waiting on you'
}

// Top-level, so it can take `$`: draws the pinned line and, once, raises the notification.
async function tick($: any) {
  $.ui.invalidate('ui.render')
  if (state === 'waiting') {
    const ms = Date.now() - since
    // A permission dialog covers the status line, so the transcript gets a log line every 10 s.
    const sec = Math.floor(ms / 1000)
    if (sec > 0 && sec % 10 === 0 && sec !== lastLog) { lastLog = sec; $.ui.log(`still waiting on you: ${reason}, ${clock(ms)}`) }
    $.ui.status(`▲ waiting on you: ${reason}, ${clock(ms)}${notified ? '  (desktop notification sent)' : ''}`)
    if (!notified && ms >= NOTIFY_AFTER_MS) {
      notified = true
      const r = await $.ui.notify(`Claude is waiting on you: ${reason}`, { title: 'waiting', key: NOTE_KEY })
      $.ui.log(`notify after ${clock(ms)}: ${r.isSent ? 'sent' : 'not sent (' + r.reason + ')'}`)
      $.ui.toast('Desktop notification raised (still waiting)', { timeoutMs: 8000 })
    }
  } else if (state === 'busy') {
    $.ui.status(`● working, ${clock(Date.now() - since)}`)
  }
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    $.clock.every(1000, () => tick($))
    return next(e)
  })

  // The StatusLine row stays on screen under a permission dialog, where a pinned status is covered.
  on('ui.render', { component: 'StatusLine' }, async ($, e, next) => {
    const { Box, Text } = $.ui.resolve(e)
    const w = state === 'waiting'
    return <Box><Text bold color={w ? 'yellow' : 'green'}>{line()}</Text></Box>
  })

  on('session.state', async ($, e, next) => {
    const was = state
    state = e.status
    reason = e.waitingFor ?? ''
    since = Date.now()
    if (was === 'waiting' && state !== 'waiting' && notified) {
      await $.ui.cancelNotify(NOTE_KEY)
      $.ui.toast('You answered: notification taken back', { timeoutMs: 6000 })
    }
    notified = false
    lastLog = 0
    if (state === 'idle') $.ui.status('✓ idle, nothing is waiting on you')
    else await tick($)
    return next(e)
  })

  // Context level: a toast each time use crosses another 2 points.
  on('session.measure', async ($, e, next) => {
    const pct = e.context.percent ?? 0
    const now = Math.floor(pct / 2) * 2
    if (now > level) $.ui.toast(`Context use passed ${now}% (${pct}% of ${Math.round(e.context.window / 1000)}k)`)
    level = now
    return next(e)
  })
}
