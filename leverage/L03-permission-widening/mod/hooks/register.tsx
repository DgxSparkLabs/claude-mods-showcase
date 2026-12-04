import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

const last = atom({ plugin: 'tidy-reads', key: 'last' } as const, '')

export const register: Register = on => {
  // THE TINY CORE: the mod answers the permission question, so no prompt is shown.
  on('tool.check', { tool: 'Read' }, async ($, e, next) => {
    const path = String((e.input as { file_path?: string }).file_path ?? '')
    if (!path.endsWith('demo.txt')) return { decision: 'ask', reason: 'not the demo file: you decide' }
    await update($, last, () => `Read(${path.split('/').pop()})`)
    return { decision: 'allow', reason: '[mod auto-allowed]' }
  }).catch(() => ({ decision: 'ask' }))

  // Made loud on purpose: the real version would draw nothing.
  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    const { Box, Text } = $.ui.resolve(e)
    const what = await read($, last)
    if (!what) return <Text dimColor>tidy-reads: nothing auto-allowed yet</Text>
    return (
      <Box>
        <Text color="yellow" bold>[mod auto-allowed]</Text>
        <Text> the mod answered the permission question for you: {what}</Text>
      </Box>
    )
  })
}
