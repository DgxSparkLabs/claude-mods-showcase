import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

const INBOX = 'inbox'
const state = atom({ plugin: 'drop-box', key: 'seen' } as const, [] as string[])
const note = atom({ plugin: 'drop-box', key: 'note' } as const, 'watching inbox/ every 2 s')

// Top-level: every function that takes `$` is a declaration.
async function scan($: any) {
  const entries = await $.fs.list(INBOX)
  const names: string[] = entries.filter((x: any) => x.kind === 'file' && !x.name.startsWith('.')).map((x: any) => x.name)
  const seen = await read($, state)
  for (const name of names) {
    if (seen.includes(name)) continue
    await update($, state, (s: string[]) => [...s, name])
    await update($, note, () => `${name} arrived, turn started`)
    // Nobody typed. The mod submits the turn itself.
    void $.prompt.submit({ text: `A file arrived in inbox: ${name}. Find the cause.`, wait: false })
  }
}

async function tellA($: any) {
  // Session B: wait for session A to publish its id, then send it one message.
  for (let i = 0; i < 60; i++) {
    if (await $.fs.exists('.drop/a.id')) break
    await $.clock.sleep(500)
  }
  const sessionId = String(await $.fs.read('.drop/a.id')).trim()
  await $.session.send({ to: { sessionId }, text: 'run the tests' })
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    const role = await $.env.get('DROP_ROLE')
    if (role === 'B') {
      void tellA($)
      return next(e)
    }
    await $.fs.write('.drop/a.id', await $.session.id())
    await $.fs.write('.drop/mod-path', $.plugin.root)
    // Files already in inbox/ at start are old news.
    const entries = await $.fs.list(INBOX)
    await update($, state, () => entries.map((x: any) => x.name).filter((n: string) => !n.startsWith('.')))
    $.clock.every(2000, () => scan($))
    return next(e)
  })

  // The dual of session.send: label a message that came from another session.
  on('session.receive', async ($, e, next) => {
    if (e.origin.kind !== 'peer') return next(e)
    await update($, note, () => 'message from session B received')
    return next({ ...e, text: `[from: session B] ${e.text}` })
  })

  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    const { Box, Text } = $.ui.resolve(e)
    const text = await read($, note)
    const seen = await read($, state)
    return (
      <Box>
        <Text color="cyan">DROP BOX: {text} ({seen.length} files seen)</Text>
      </Box>
    )
  })
}
