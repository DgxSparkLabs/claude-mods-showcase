import type { Register } from 'claude-code'

const GREEN = 0x3fb950
const RED = 0xf85149
const NONE = 0x01000000
const LINE = /^(test_\w+) \(.*\) \.\.\. (ok|FAIL|ERROR)\s*$/

// Top-level, so it can take `$`: the output of a Bash result, or '' when it is not a verbose unittest run.
function results(out: any): { name: string; ok: boolean }[] {
  // A failed command (exit 1) hands over the text the model read, a plain string.
  const text = typeof out === 'string' ? out : `${out?.stdout ?? ''}\n${out?.stderr ?? ''}`
  const rows: { name: string; ok: boolean }[] = []
  for (const line of text.split('\n')) {
    const m = LINE.exec(line)
    if (m) rows.push({ name: m[1], ok: m[2] === 'ok' })
  }
  return rows
}

// One Raster cell is [code point, foreground, background], three little-endian u32 each.
function pack(rows: { ok: boolean }[], columns: number): string {
  const words = new Uint32Array(rows.length * 3)
  rows.forEach((r, i) => {
    words[i * 3] = 0x25a0 // a filled square
    words[i * 3 + 1] = r.ok ? GREEN : RED
    words[i * 3 + 2] = NONE
  })
  return new Uint8Array(words.buffer).toBase64()
}

// Top-level, so it can take `$`: the tree that stands for a test run.
function grid($: any, e: any, command: string, rows: { name: string; ok: boolean }[]) {
  const { Box, Text, Raster } = $.ui.resolve(e)
  const failed = rows.filter(r => !r.ok)
  return (
    <Box flexDirection="column">
      <Text bold>Bash<Text dimColor>({command})</Text></Text>
      <Raster key="grid" columns={rows.length} rows={1} cells={pack(rows, rows.length)} />
      <Text color={failed.length ? 'red' : 'green'}>
        {rows.length} tests, {failed.length} failed
      </Text>
      {failed.map(r => (
        <Text key={r.name} color="red">  x {r.name}</Text>
      ))}
      <Text dimColor>drawn by testgrid (ctrl+o shows the raw output)</Text>
    </Box>
  )
}

export const register: Register = on => {
  // A folded run of tool calls is one count line; unfold it so each Bash call is a row we can draw.
  on('ui.render', { component: 'ToolGroup' }, async ($, e, next) => {
    const p: any = e.props
    if (p.isExpanded || !p.calls.some((c: any) => c.tool === 'Bash')) return next(e)
    return next({ ...e, props: { ...p, isExpanded: true } })
  })

  on('ui.render', { component: 'ToolUse' }, async ($, e, next) => {
    const p: any = e.props
    if (p.tool !== 'Bash' || !p.output) return next(e)
    const rows = results(p.output)
    if (rows.length === 0) return next(e)
    return grid($, e, String((p.input as any)?.command ?? ''), rows)
  })

  // The result block under a standalone Bash row: empty when the row above already drew the grid.
  on('ui.render', { component: 'ToolResult' }, async ($, e, next) => {
    const p: any = e.props
    if (p.tool !== 'Bash' || results(p.output).length === 0) return next(e)
    const { Box } = $.ui.resolve(e)
    return <Box />
  })

  on('ui.render', { component: 'CodeBlock' }, async ($, e, next) => {
    const p: any = e.props
    if (!p.isClosed || !['sh', 'bash', 'shell'].includes(p.language)) return next(e)
    const { Box, Text, Button } = $.ui.resolve(e)
    return (
      <Box flexDirection="column" borderStyle="round" paddingX={1}>
        <Text>$ {p.source.trim()}</Text>
        <Button key="run" label="Run" hotkey="r" variant="primary"
          onPress={async () => {
            await $.tool.call({ tool: 'Bash', command: p.source.trim() })
            $.ui.toast('Ran it')
          }} />
      </Box>
    )
  })
}
