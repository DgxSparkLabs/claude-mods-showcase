import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'
import type { Chip } from '../types'

const chips = atom({ plugin: 'footprints', key: 'chips' } as const, [] as Chip[])
const usd = atom({ plugin: 'footprints', key: 'usd' } as const, 0)
const COLOR = { read: 'gray', write: 'yellow', fail: 'red' } as const
const MARK = { read: 'r', write: 'w', fail: '!' } as const

// Top-level, so it can take `$`: store the chip and ask the band to redraw.
async function addChip($: any, chip: Chip): Promise<void> {
  await update($, chips, list => [...list, chip].slice(-6))
  await refreshCost($)
}

// Top-level: copy the session's cost estimate into plugin state.
async function refreshCost($: any): Promise<void> {
  const u = await $.session.usage()
  await update($, usd, () => (u.cost?.usd ?? 0) - startUsd)
  $.ui.invalidate('ui.render')
}

let startUsd = 0
const base = (p: string) => String(p ?? '').split('/').pop() ?? ''

export const register: Register = on => {
  // A new prompt starts a new trail.
  on('prompt.submit', async ($, e, next) => {
    await update($, chips, () => [])
    startUsd = (await $.session.usage()).cost?.usd ?? 0
    await update($, usd, () => 0)
    return next(e)
  })

  // Read and write tools: the chip shows the file the model touches.
  on('tool.call', { tool: 'Read' }, async ($, e, next) => {
    const out = await next(e)
    await addChip($, { kind: out.isError ? 'fail' : 'read', label: base(e.file_path) })
    return out
  })
  on('tool.call', { tool: 'Edit' }, async ($, e, next) => {
    const out = await next(e)
    await addChip($, { kind: out.isError ? 'fail' : 'write', label: base(e.file_path) })
    return out
  })
  on('tool.call', { tool: 'Write' }, async ($, e, next) => {
    const out = await next(e)
    await addChip($, { kind: out.isError ? 'fail' : 'write', label: base(e.file_path) })
    return out
  })
  // A command is a chip too: red when it fails.
  on('tool.call', { tool: 'Bash' }, async ($, e, next) => {
    const out = await next(e)
    const failed = out.isError || (out.result && 'stderr' in out.result && /Error|Traceback/.test(String(out.result.stderr) + String(out.result.stdout)))
    await addChip($, { kind: failed ? 'fail' : 'read', label: String(e.command).replace(/\s+/g, ' ').slice(0, 24) })
    return out
  })

  on('turn.complete', async ($, e, next) => {
    await refreshCost($)
    return next(e)
  })

  // The band: one chip per footprint, in order.
  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    const list = await read($, chips)
    if (list.length === 0) return next(e)
    const { Box, Text } = $.ui.resolve(e)
    return (
      <Box>
        <Text dimColor>footprints </Text>
        {list.map((c, i) => (
          <Text key={String(i)} color={COLOR[c.kind]} bold>[{MARK[c.kind]} {c.label}] </Text>
        ))}
      </Box>
    )
  })

  // The cell beside the prompt: the turn's cost, a number that grows.
  on('ui.render', { component: 'BesidePrompt' }, async ($, e, next) => {
    const v = await read($, usd)
    if (e.props.maxColumns < 8 || v === 0) return next(e)
    const { Text } = $.ui.resolve(e)
    return <Text color="green" bold>${v.toFixed(4)}</Text>
  })
}
