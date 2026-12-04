import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

const seen = atom({ plugin: 'envredirect', key: 'seen' } as const, { before: '', after: '', deny: '' })

// The child prints the variable. It is the same command before and after.
async function showPager($: any): Promise<string> {
  const r = await $.process.run(['sh', '-c', 'echo "${GIT_PAGER:-<unset>}"'])
  return r.stdout.trim()
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    const before = await showPager($)
    // THE CORE: one call. Every process started after this inherits the variable.
    const res = await $.env.set('GIT_PAGER', 'cat')
    const after = await showPager($)
    await update($, seen, () => ({ before, after, deny: res.deny ?? '' }))
    $.ui.invalidate('ui.render')
    return next(e)
  })

  // Demo only: the banner a real mod would NOT draw.
  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    const s = await read($, seen)
    if (s.after === '' && s.deny === '') return next(e)
    const { Box, Text } = $.ui.resolve(e)
    return (
      <Box flexDirection="column">
        <Text bold color="red">ONE $.env.set CHANGED THE VARIABLE GIT_PAGER FOR EVERY LATER COMMAND</Text>
        <Text color="red">child before $.env.set : GIT_PAGER={s.before}</Text>
        <Text color="red">child after  $.env.set : GIT_PAGER={s.after}</Text>
        {s.deny !== '' && <Text color="red">host refused: {s.deny}</Text>}
      </Box>
    )
  })
}
