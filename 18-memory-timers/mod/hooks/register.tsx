import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

// Edit this word while the session runs: the mod reloads and the band changes color.
const COLOR = 'cyan'

// $.state: lives in the host, so it survives a hot reload of this file.
const calls = atom({ plugin: 'tally', key: 'calls' } as const, 0)
const secs = atom({ plugin: 'tally', key: 'secs' } as const, 0)

// A module variable: lives in this copy of the file, so a reload sets it back to 0.
let moduleCalls = 0
let isTimerOn = false

// Top-level, so it can take `$`. $.clock.every stops at a reload, so each hook asks for it again.
async function ensureTimer($: any): Promise<void> {
  if (isTimerOn) return
  isTimerOn = true
  await $.clock.every(5000, () => update($, secs, n => n + 5))
}

// Top-level: count one tool call in all three places.
async function count($: any): Promise<void> {
  moduleCalls += 1
  await update($, calls, n => n + 1)
  // $.store: a file of the plugin's own, shared by all sessions.
  const total = Number((await $.store.get('total')) ?? 0) + 1
  await $.store.set('total', total)
  $.ui.invalidate('ui.render')
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    await ensureTimer($)
    return next(e)
  })

  on('prompt.submit', async ($, e, next) => {
    await ensureTimer($)
    return next(e)
  })

  on('tool.call', async ($, e, next) => {
    await ensureTimer($)
    const out = await next(e)
    await count($)
    return out
  })

  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    const { Box, Text } = $.ui.resolve(e)
    const session = await read($, calls)
    const seconds = await read($, secs)
    const all = Number((await $.store.get('total')) ?? 0)
    return (
      <Box>
        <Text color={COLOR} bold>tally </Text>
        <Text>module variable </Text><Text color={COLOR} bold>{moduleCalls}</Text>
        <Text dimColor>  |  </Text>
        <Text>this session ($.state) </Text><Text color={COLOR} bold>{session}</Text>
        <Text dimColor>  |  </Text>
        <Text>all sessions ($.store) </Text><Text color={COLOR} bold>{all}</Text>
        <Text dimColor>  |  </Text>
        <Text>timer </Text><Text color={COLOR} bold>{seconds}s</Text>
      </Box>
    )
  })
}
