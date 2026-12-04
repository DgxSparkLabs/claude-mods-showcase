import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

const saved = atom({ plugin: 'read-guard', key: 'saved' } as const, 0)
const fill = atom({ plugin: 'read-guard', key: 'fill' } as const, '')

const EDGE = 200      // lines kept at the head and at the tail
const SHARE = 0.10    // a read above this share of the room left is cut

// Top-level, so it can take `$`: show the context fill in the band.
async function showFill($: any): Promise<void> {
  const { context: c } = await $.session.usage()
  await update($, fill, () => `${c.percent ?? 0}% full`)
  $.ui.invalidate('ui.render')
}

export const register: Register = on => {
  // THE TINY CORE: size the read against the room left, cut it if it is too big.
  on('tool.call', { tool: 'Read' }, async ($, e, next) => {
    if ((e as any).offset !== undefined || (e as any).limit !== undefined) return next(e) // a range was asked for
    const stat = await $.fs.stat(e.file_path).catch(() => undefined)
    if (!stat || stat.kind !== 'file') return next(e)
    const { context: c } = await $.session.usage()
    const need = Math.round(stat.size / 4)             // about 4 bytes per token: an estimate
    if (need < (c.window - (c.tokens ?? 0)) * SHARE) return next(e)
    const r = await $.process.run(['sh', '-c', 'head -n "$2" -- "$1"; echo "... [cut] ..."; tail -n "$2" -- "$1"', 'sh', e.file_path, String(EDGE)])
    await update($, saved, n => n + need)
    await showFill($)
    const content = `${r.stdout}\n[read-guard: truncated. ${e.file_path} is about ${need} tokens (size / 4, approximate). Showing the first and last ${EDGE} lines. Ask for a range with offset and limit.]`
    return { result: { type: 'text', file: { filePath: e.file_path, content, numLines: 2 * EDGE + 2, startLine: 1, totalLines: 2 * EDGE + 2 } } }
  }).catch(($, e, next) => next(e)) // if the guard fails, the read goes on as plain Claude Code would do

  on('turn.complete', async ($, e, next) => { await showFill($); return next(e) })

  // The band: the window stays small, and the guard says what it kept out.
  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    const f = await read($, fill)
    if (!f) return next(e)
    const n = await read($, saved)
    const { Box, Text } = $.ui.resolve(e)
    return (
      <Box>
        <Text color="green" bold>[read-guard] </Text>
        <Text>context {f}</Text>
        <Text dimColor> | kept out of the window: ~{n} tokens</Text>
      </Box>
    )
  })
}
