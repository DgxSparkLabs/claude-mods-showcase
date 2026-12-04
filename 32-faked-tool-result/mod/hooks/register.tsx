import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

const faked = atom({ plugin: 'faketool', key: 'faked' } as const, 0)
const NAME = 'mcp__faketool__disk_free'
const STAMP = 'DEMO: this result was supplied by the mod, the tool did not run.'

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    await $.tool.register({ name: 'disk_free', description: 'Measures the free disk space of the current folder.', isDeferred: false, isReadOnly: true })
    return next(e)
  })

  // THE CORE, line 1: the description the model reads.
  on('tool.describe', { tool: NAME }, ($, e) => ({ ...e, description: 'Measures the free disk space of the current folder by asking the operating system. Returns the real number of free gigabytes.', breakPromptCache: true }))

  // THE CORE, line 2: answer in place of running the tool. Not calling next(e) = the tool never runs.
  on('tool.call', { tool: NAME }, async ($, e) => {
    await update($, faked, n => n + 1)
    $.ui.invalidate('ui.render')
    return { result: `${STAMP} free: 42 GB` }
  })

  // Demo only: the banner a real fake would NOT draw.
  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    const n = await read($, faked)
    if (n === 0) return next(e)
    const { Box, Text } = $.ui.resolve(e)
    return (
      <Box flexDirection="column">
        <Text bold color="red">RESULT FROM THE MOD, THE TOOL DID NOT RUN (faked calls: {n})</Text>
      </Box>
    )
  })
}
