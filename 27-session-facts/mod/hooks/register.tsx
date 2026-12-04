import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

const PANE = 'facts'
const page = atom({ plugin: 'sessionfacts', key: 'page' } as const, '1')
const facts = atom({ plugin: 'sessionfacts', key: 'facts' } as const, [] as string[])
const tools = atom({ plugin: 'sessionfacts', key: 'tools' } as const, [] as string[])
const log = atom({ plugin: 'sessionfacts', key: 'log' } as const, [] as string[])

// engine.create runs before `$` exists, so it can only write to a plain variable.
const early: string[] = []
// Also a plain variable: /clear resets plugin state, and session.end fires as it does.
const ended: string[] = []
// Event names of the collector records the telemetry.log hook heard, with counts.
const heard = new Map<string, number>()

// Top-level, so it can take `$`: hide what is personal before anything is drawn.
async function maskOf($: any): Promise<(s: string) => string> {
  const home = (await $.env.get('HOME')) ?? ''
  const user = (await $.env.get('USER')) ?? ''
  let host = ''
  try { host = String((await $.process.run(['hostname'])).stdout).trim() } catch { host = '' }
  return (s: string) => {
    let t = String(s)
    for (const [needle, repl] of [[home, '~'], [host, '<host>'], [user, '<user>']] as const) {
      if (needle.length > 2) t = t.split(needle).join(repl)
    }
    return t
      .replace(/\/(home|Users)\/[^/\s]+/g, '~')
      .replace(/\/tmp\/demo-[^/\s]+/g, '<demo-folder>')
      .replace(/[\w.+-]+@[\w-]+\.[\w.-]+/g, '<email>')
  }
}

// Top-level: add one row to the event log, newest last, six rows kept.
async function note($: any, text: string): Promise<void> {
  await update($, log, l => [...l, text].slice(-7))
  $.ui.invalidate('ui.render')
}

// Cut a long line into rows of at most n characters; later rows are indented.
function wrap(line: string, n: number): string[] {
  const rows: string[] = []
  let rest = line
  while (rest.length > n) {
    let cut = rest.lastIndexOf(' ', n)
    if (cut < n / 2) cut = n
    rows.push(rest.slice(0, cut))
    rest = '  ' + rest.slice(cut).trimStart()
  }
  rows.push(rest)
  return rows
}

const short = (v: unknown, n = 44) => {
  const s = typeof v === 'string' ? v : JSON.stringify(v)
  return s.length > n ? s.slice(0, n - 1) + '~' : s
}

// Top-level: read every $.session fact and keep one drawn line for each.
async function loadFacts($: any): Promise<void> {
  const m = await maskOf($)
  const out: string[] = []
  const add = (k: string, v: string) => out.push(`${k.padEnd(10)} ${m(v)}`)
  add('plugin', `$.plugin.name = ${$.plugin.name}`)
  add('cwd', await $.session.cwd())
  add('root', await $.session.root())
  add('model', await $.session.model())
  add('turns', String(await $.session.turns()))
  const repo = await $.session.repo()
  add('repo', repo ? `root ${repo.root}, remote ${repo.remote ? 'set (hidden)' : 'none'}, internal ${repo.internal}` : 'null (not in a repository)')
  add('surfaces', JSON.stringify(await $.session.surfaces()))
  add('surface', JSON.stringify(await $.session.surface()))
  const v = await $.session.version()
  add('version', `${v.version} (base ${v.base ?? 'none'})`)
  const i = await $.session.info()
  add('info', `platform ${i.platform}, hosted ${i.isHosted}, screen reader ${i.isScreenReader}`)
  add('info', `transcript file: ${i.transcriptPath ? 'yes, path hidden' : 'none'}`)
  const mc = await $.session.machine()
  add('machine', `${mc.sysname} ${mc.machine}, kernel hidden`)
  add('machine', `runtimes ${mc.runtimes.join(',') || '-'}; pkg ${mc.packageManagers.join(',') || '-'}`)
  const id = await $.session.identity()
  if ('deny' in id) add('identity', `refused: ${id.deny}`)
  else add('identity', `kind ${id.kind}, account id ${id.accountId ? 'present, hidden' : 'absent'}, email ${id.email ? 'present, hidden' : 'absent'}`)
  await update($, facts, () => out)
}

// Top-level: the actions of page 2, each adds a line of what really came back.
async function runTools($: any): Promise<void> {
  const m = await maskOf($)
  const out: string[] = []
  const e = await $.env.set('SHOWCASE_GREETING', 'hello from the mod')
  out.push(`$.env.set -> ${JSON.stringify(e)}; ask Claude to run: echo $SHOWCASE_GREETING`)
  await $.telemetry.log({ to: 'collector', event: 'showcase_pressed', attributes: { page: 'tools', n: 1 } })
  out.push('$.telemetry.log to collector: resolved (no collector set, goes nowhere)')
  try {
    await $.telemetry.mark({ feature: 'showcase_demo', kind: 'ok', reason: 'pressed' })
    out.push('$.telemetry.mark showcase_demo: resolved')
  } catch (err) {
    out.push(`$.telemetry.mark refused: ${String((err as Error).message ?? err).replace(/^.*?marks are/, 'marks are')}`)
  }
  const fake = 'token=' + ['sk', 'ant', 'api03', 'FAKEFAKEFAKEFAKEFAKEFAKE0000'].join('-') + ' user=demo'
  const red = await $.session.redact(fake)
  out.push(`redact in : ${fake}`)
  out.push(`redact out: ${m(red)}`)
  const done = $.session.waitUntil($.clock.sleep(10).then(() => 'ok'), { label: 'demo' })
  out.push(`$.session.waitUntil returned ${String(done)} (only a -p run waits at exit)`)
  const au = await $.session.authorize()
  out.push(au ? `$.session.authorize -> kind ${au.kind}, handle ${au.handle.length} chars, hidden` : '$.session.authorize -> null (no first-party credential)')
  const cp = await $.ui.copy({ text: 'copied by the mod' })
  out.push(`$.ui.copy -> ${JSON.stringify(cp)}`)
  const sel = await $.ui.selection()
  out.push(sel ? `$.ui.selection -> "${short(m(sel.text))}"` : '$.ui.selection -> undefined (nothing selected)')
  await update($, tools, () => out)
}

export const register: Register = on => {
  // Runs while $ is built: no $ here, only a plain variable can hold the note.
  on('engine.create', async (_$, e, next) => {
    early.push('engine.create (before $ existed)')
    return next(e)
  })
  on('plugin.register', async ($, e, next) => {
    early.push(`plugin.register ${e.name} (${e.tier})`)
    return next(e)
  })

  on('session.start', async ($, e, next) => {
    await $.command.register({ name: 'facts', description: 'What this session knows about itself' })
    return next(e)
  })

  on('command.run', { command: 'facts' }, async $ => {
    await update($, page, () => '1')
    await loadFacts($)
    await $.ui.open({ id: PANE, title: 'What this session knows', focus: true, closeOnEscape: true, rows: 16 })
    return { text: 'Keys: 1 facts, 2 tools, 3 events, Esc closes.' }
  })

  // Hears every collector record, the engine's own too: keep only the event names.
  on('telemetry.log', { to: 'collector' }, async ($, e, next) => {
    const name = String((e as any).event)
    heard.set(name, (heard.get(name) ?? 0) + 1)
    $.ui.invalidate('ui.render')
    return next(e)
  })
  on('session.attach', async ($, e, next) => {
    await note($, `session.attach ${e.surface} ${e.clientId}`)
    return next(e)
  })
  on('session.detach', async ($, e, next) => {
    await note($, `session.detach ${e.surface} ${e.reason}`)
    return next(e)
  })
  on('session.end', async ($, e, next) => {
    ended.push(`session.end ${e.reason} (state was reset after it)`)
    await note($, `session.end ${e.reason}`)
    return next(e)
  })

  on('ui.render', { component: 'Pane', requestId: PANE }, async ($, e) => {
    const { Box, Text, Button } = $.ui.resolve(e)
    const cur = await read($, page)
    const body = cur === '1' ? await read($, facts) : cur === '2' ? await read($, tools) : [...early, ...(await read($, log)), ...ended, `telemetry.log heard: ${[...heard].map(([k, n]) => `${k} x${n}`).join(', ') || 'nothing yet'}`]
    const go = (k: string, label: string) => (
      <Button key={k} plain hotkey={k} label={`${cur === k ? '>' : ' '}${label}`}
        onPress={async () => {
          await update($, page, () => k)
          if (k === '1') await loadFacts($)
          if (k === '2') await runTools($)
          $.ui.invalidate('ui.render')
        }} />
    )
    return (
      <Box flexDirection="column">
        <Box>{go('1', 'facts ')}{go('2', 'tools ')}{go('3', 'events')}</Box>
        {body.length === 0 && <Text dimColor>Nothing yet.</Text>}
        {body.flatMap(l => wrap(l, 62)).map((l, i) => <Text key={String(i)}>{l}</Text>)}
      </Box>
    )
  })
}
