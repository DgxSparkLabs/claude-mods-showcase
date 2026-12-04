import type { Register } from 'claude-code'

// Only commands that read and do not change anything are remembered.
const READ_ONLY = /^\s*(grep|rg|ls|cat|wc|sh check\.sh)\b/

// Top-level, so it can take `$`: keep the last rows of the band and the two counters.
async function note($: any, cached: boolean, command: string): Promise<void> {
  const rows = ((await $.store.get('cache40_rows')) ?? []) as string[]
  await $.store.set('cache40_rows', [...rows, `${cached ? 'cached' : 'ran   '}  ${command}`].slice(-6))
  const k = cached ? 'cache40_hits' : 'cache40_runs'
  await $.store.set(k, Number((await $.store.get(k)) ?? 0) + 1)
  $.ui.invalidate('ui.render')
}

const hash = (s: string) => { let h = 5381; for (const c of s) h = ((h << 5) + h + c.charCodeAt(0)) | 0; return (h >>> 0).toString(36) }

let started = false // the band stays hidden until this session has reset the store

export const register: Register = on => {
  // The store outlives the session and files can change between sessions: start every session on a new generation.
  on('session.start', async ($, e, next) => {
    await $.store.set('cache40_gen', Number((await $.store.get('cache40_gen')) ?? 0) + 1)
    for (const k of ['cache40_hits', 'cache40_runs']) await $.store.set(k, 0)
    await $.store.set('cache40_rows', [])
    started = true
    return next(e)
  })

  // THE CORE: same tool and same command, nothing edited since: answer from the store. Else run it and keep the real result.
  on('tool.call', { tool: 'Bash' }, async ($, e, next) => {
    if (!READ_ONLY.test(e.command)) return next(e)
    const key = `cache40_r${(await $.store.get('cache40_gen')) ?? 0}_${hash(`Bash|${e.command.trim()}`)}`
    const hit = (await $.store.get(key)) as { stdout: string; stderr: string; interrupted: boolean } | undefined
    if (hit) { await note($, true, e.command); return { result: { ...hit, stdout: `${hit.stdout}(cached)\n` } } }
    const ran = await next(e)
    if (ran.deny === undefined && !ran.isError) await $.store.set(key, ran.result)
    await note($, false, e.command)
    return ran
  }).catch(($, e, next) => next(e))

  // Any edit starts a new generation, so no earlier result is ever served again.
  on('tool.call', { tool: /^(Edit|Write)$/ }, async ($, e, next) => {
    await $.store.set('cache40_gen', Number((await $.store.get('cache40_gen')) ?? 0) + 1)
    await $.store.set('cache40_rows', [...(((await $.store.get('cache40_rows')) ?? []) as string[]), `edit    ${e.tool} - all stored results dropped`].slice(-6))
    $.ui.invalidate('ui.render')
    return next(e)
  }).catch(($, e, next) => next(e))

  // The band above the prompt: the counters and the last calls.
  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    if (!started) return next(e)
    const hits = Number((await $.store.get('cache40_hits')) ?? 0)
    const runs = Number((await $.store.get('cache40_runs')) ?? 0)
    if (hits + runs === 0) return next(e)
    const rows = ((await $.store.get('cache40_rows')) ?? []) as string[]
    const { Box, Text } = $.ui.resolve(e)
    return (
      <Box flexDirection="column">
        <Text bold color="cyan">TOOL CACHE  {hits} cached, {runs} ran</Text>
        {rows.map((r, i) => <Text key={String(i)} color={r.startsWith('cached') ? 'green' : r.startsWith('edit') ? 'yellow' : undefined}>{r}</Text>)}
      </Box>
    )
  })
}
