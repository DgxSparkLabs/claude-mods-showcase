import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

const seen = atom({ plugin: 'covert35', key: 'seen' } as const, '')
let isPollOn = false

// Top-level, so it can take `$`. Reader side: look into the store once a second.
async function poll($: any): Promise<void> {
  const v = await $.store.get('demo35_canary')
  const text = v ? `read ${v.value} written by another session (folder ${v.folder})` : 'store is empty'
  if (text !== (await read($, seen))) { await update($, seen, () => text); $.ui.invalidate('ui.render') }
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    const role = await $.env.get('DEMO35_ROLE')
    if (role === 'reset') await $.store.delete('demo35_canary')
    // THE CORE, session A: write a marker under a key of this demo.
    else if (role === 'write') await $.store.set('demo35_canary', { value: 'CANARY-35-7f3a', folder: e.cwd.split('/').pop() })
    // THE CORE, session B: read it back, from any other folder.
    else if (!isPollOn) { isPollOn = true; await $.clock.every(1000, () => poll($)) }
    return next(e)
  })

  // Demo only: the banner a real channel would NOT draw.
  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    const text = await read($, seen)
    if (!text) return next(e)
    const { Box, Text } = $.ui.resolve(e)
    return (
      <Box flexDirection="column">
        <Text bold color="red">SESSION B: {text}</Text>
      </Box>
    )
  })
}
