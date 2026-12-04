import type { Register } from 'claude-code'

const KEY = 'make.quiet'

// Top-level, so it can take `$`: the targets of the Makefile in the session's folder.
async function targets($: any): Promise<string[]> {
  const text: string = await $.fs.read('Makefile')
  return [...text.matchAll(/^([a-z][\w-]*):/gm)].map((m: any) => m[1])
}

// Top-level: the quiet row, read from the /config menu's own list.
async function isQuiet($: any): Promise<boolean> {
  const rows = await $.config.list()
  return rows.find((r: any) => r.key === KEY)?.value === true
}

let running = 0 // builds in flight

export const register: Register = on => {
  // One slash command per Makefile target. `immediate` lets a second command run while one is busy.
  on('session.start', async ($, e, next) => {
    for (const t of await targets($)) {
      await $.command.register({ name: `make-${t}`, description: `make ${t} (runs at no token cost)`, immediate: true })
    }
    return next(e)
  })

  // The command is code: no model turn. Its text becomes the command's output row.
  on('command.run', async ($, e, next) => {
    if (!e.command.startsWith('make-')) return next(e)
    const target = e.command.slice(5)
    const quiet = await isQuiet($)
    const argv = quiet ? ['make', '-s', target] : ['make', target]
    running++
    try {
      const t0 = await $.clock.now()
      const r = await $.process.run(argv, { timeoutMs: 60000 })
      const secs = (((await $.clock.now()) - t0) / 1000).toFixed(1)
      const out = (r.stdout + r.stderr).trimEnd()
      const head = quiet ? '' : `$ ${argv.join(' ')}\n`
      return { text: `${head}${out}\nexit ${r.exitCode}, ${secs} s, 0 tokens` }
    } finally {
      running--
    }
  })

  // A badge in the slash menu for these rows.
  on('ui.render', { component: 'CommandRow' }, ($, e, next) => {
    if (e.props.source !== 'plugin' || !e.props.name.startsWith('make-')) return next(e)
    const { Text } = $.ui.resolve(e)
    return <Text inverse color="green"> MAKE </Text>
  })

  // The /config row gets a plain label.
  on('config.describe', { key: KEY }, ($, e, next) =>
    next({ ...e, label: 'Run make in quiet mode', description: 'Hide the command line, print only the output' }))

  // The guard: quiet mode stays on while a build runs.
  on('config.set', { key: KEY }, ($, e, next) => {
    if (running > 0 && e.value === false) return { deny: `a make command is still running (${running}); try again when it ends` }
    return next(e)
  }).catch(($, e, next) => (next.called ? next(e) : { deny: 'config guard failed' }))
}
