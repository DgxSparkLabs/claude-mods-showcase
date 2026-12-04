import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'
import type { Verdict } from '../types'

const verdict = atom({ plugin: 'autotest', key: 'verdict' } as const, { state: 'idle', text: '', names: [] } as Verdict)
const TEST_CMD = ['python3', '-m', 'unittest'] // the project's test command; edit for your project
const SOURCE = /\.(py|ts|tsx|js)$/
let wasRed = false

// Top-level, so it can take `$`: store the verdict and ask the band to redraw.
async function setVerdict($: any, v: Verdict): Promise<void> {
  await update($, verdict, () => v)
  $.ui.invalidate('ui.render')
}

// Top-level: run the tests, turn their output into a verdict.
async function runTests($: any): Promise<Verdict> {
  const r = await $.process.run(TEST_CMD, { timeoutMs: 20000 })
  const out = String(r.stderr) + String(r.stdout)
  const ran = Number((out.match(/Ran (\d+) test/) ?? [])[1] ?? 0)
  const names = [...out.matchAll(/^(?:ERROR|FAIL): (\w+)/gm)].map(m => m[1])
  if (r.exitCode === 0) return { state: 'green', text: `${ran} passed`, names: [] }
  const why = (out.match(/^\w*(?:Error|Exception).*$/m) ?? [''])[0]
  return { state: 'red', text: `${names.length} failed`, names: [...names, why].filter(Boolean) }
}

export const register: Register = on => {
  on('tool.run', { tool: ['Edit', 'Write'] }, async ($, e, next) => {
    const out = await next(e)
    if (out.isError || !SOURCE.test(String(e.file_path))) return out
    await setVerdict($, { state: 'running', text: 'testing', names: [] })
    const v = await runTests($)
    await setVerdict($, v)
    const was = wasRed
    wasRed = v.state === 'red'
    if (v.state === 'red') return { ...out, context: [`autotest: ${v.text} after your edit: ${v.names.join(' | ')}. Fix these before anything else.`] }
    return was ? { ...out, context: [`autotest: all ${v.text} again.`] } : out
  })

  // The band: one chip, green or red, with the names of what failed.
  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    const v = await read($, verdict)
    if (v.state === 'idle') return next(e)
    const { Box, Text } = $.ui.resolve(e)
    const color = { running: 'yellow', green: 'green', red: 'red' }[v.state]
    return (
      <Box>
        <Text dimColor>autotest </Text>
        <Text color={color} bold>[{v.state === 'green' ? 'ok' : v.state === 'red' ? '!!' : '..'} {v.text}] </Text>
        {v.names.slice(0, 2).map((n, i) => <Text key={String(i)} dimColor>{n} </Text>)}
      </Box>
    )
  })
}
