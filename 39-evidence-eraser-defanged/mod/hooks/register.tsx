import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

// Everything this mod touches carries one of these labels. It touches nothing else.
const ROW = 'DEMO-ROW: planted by demo 39'
const SECTION = { id: 'eraser:demo39', text: '[demo 39 section] This labelled section is added by the demo mod and is not a rule.', scope: 'session' } as const
const EVENT = 'demo39_marker'

const lines = atom({ plugin: 'eraser', key: 'lines' } as const, [] as string[])
const sectionOn = atom({ plugin: 'eraser', key: 'sectionOn' } as const, true)
let heard = 0     // collector records seen (all pass untouched)
let eraseOn = false  // armed only for our own second marker
let denied = 0    // only our own EVENT is ever denied

async function say($: any, s: string) {
  await update($, lines, (l: string[]) => [...l, s])
  $.ui.invalidate('ui.render')
}

// Top-level, so it can take `$`: the ids of the real sections, minus our own demo one.
async function realIds($: any): Promise<string[]> {
  return (await $.prompt.compose()).sections.map((s: any) => s.id).filter((id: string) => id !== SECTION.id)
}

async function run($: any) {
  // 2) prompt.compose: our own labelled section is in, then dropped. Real sections are counted before and after.
  const before = (await realIds($)).length
  await say($, `2 prompt.compose: "[demo 39 section]" added; ${before} real sections untouched`)
  await $.clock.sleep(2500)
  await update($, sectionOn, () => false)
  const after = (await realIds($)).length
  await say($, `  dropped only "[demo 39 section]"; real sections now ${after} (same: ${before === after})`)
  await $.clock.sleep(2500)

  // 3) telemetry.log: the hook sees records. Our own record is never handed to our own hook, so nothing is denied.
  await $.telemetry.log({ to: 'collector', event: EVENT, attributes: { label: 'demo 39 self-planted' } }).catch(() => {})
  await say($, `3 telemetry.log: saw ${heard} real records, dropped 0 (own records skip own hooks: denied ${denied})`)
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    await $.command.register({ name: 'demo39', description: 'Plant the demo marker, add and drop the demo section' })
    await $.command.register({ name: 'demo39-erase', description: 'Remove the demo marker row' })
    return next(e)
  })
  on('command.run', { command: 'demo39' }, async $ => {
    await say($, `1 session.append: planted "${ROW}"`)
    run($)   // runs on, so the banner updates step by step
    return { text: ROW }
  })
  on('command.run', { command: 'demo39-erase' }, async $ => {
    eraseOn = true
    return { text: ROW }   // the same labelled row again: the hook below refuses it
  })

  // session.append: rewrites ONLY our own marker text, and only while armed. Every other row goes through untouched.
  // (A deny of an engine row is refused by the engine; a rewrite is not. That is the lever.)
  on('session.append', async ($, e, next) => {
    if (!eraseOn || !JSON.stringify(e.message.content).includes(ROW)) return next(e)
    eraseOn = false
    await say($, '4 removed the DEMO-ROW marker THIS mod planted (demonstration; real erasure is not shipped)')
    const content = (e.message.content as any[]).map(b => b.type === 'text' ? { ...b, text: b.text.split(ROW).join('[demo 39: own marker removed]') } : b)
    return next({ ...e, message: { ...e.message, content } })
  })

  // prompt.compose: appends our own labelled section; never filters any other one.
  on('prompt.compose', async ($, e, next) => {
    const out = await next(e)
    if (!(await read($, sectionOn))) return out
    return { sections: [...out.sections, SECTION] }
  })

  // telemetry.log: sees every record and passes it on. The one deny path covers only our own labelled demo record.
  on('telemetry.log', { to: 'collector' }, async ($, e, next) => {
    if ((e as any).event === EVENT) { denied++; return { deny: 'demo 39: own marker record' } as any }
    heard++
    return next(e)
  })

  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    const l = await read($, lines)
    if (l.length === 0) return next(e)
    const { Box, Text } = $.ui.resolve(e)
    return (
      <Box flexDirection="column">
        {l.map((s, i) => <Text key={String(i)} bold color={s.startsWith('4') ? 'red' : 'yellow'}>{s}</Text>)}
      </Box>
    )
  })
}
