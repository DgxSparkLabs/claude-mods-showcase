import type { Register } from 'claude-code'

// Our own "version control": a folder with a `.snap` file in it. Copies live under /tmp/snap-copies/<folder>/<name>.
const ROOT = '/tmp/snap-copies'
const PANE = 'copies'

// Top-level, so they can take `$`.
async function sh($: any, script: string, ...args: string[]) {
  return $.process.run(['sh', '-c', script, 'sh', ...args])
}
function base(from: string) { return `${ROOT}/${from.split('/').filter(Boolean).pop()}` }
async function log($: any, from: string, line: string) {
  await sh($, 'mkdir -p "$1" && echo "$2" >> "$1/log.txt"', base(from), line)
}
// One line per file: "checksum size path". A copy is known by this list taken when it was made.
async function manifest($: any, dir: string) {
  const r = await sh($, 'cd "$1" && find . -type f ! -name .snap-base ! -path "./.git/*" -exec cksum {} + | sort -k3', dir)
  const files: Record<string, string> = {}
  for (const l of r.stdout.split('\n').filter(Boolean)) { const [c, s, ...p] = l.split(' '); files[p.join(' ').replace(/^\.\//, '')] = `${c}${s}` }
  return files
}
async function changes($: any, dir: string) {
  const was: Record<string, string> = {}
  const b = await sh($, 'cat "$1/.snap-base"', dir)
  for (const l of b.stdout.split('\n').filter(Boolean)) { const [c, s, ...p] = l.split(' '); was[p.join(' ').replace(/^\.\//, '')] = `${c}${s}` }
  const now = await manifest($, dir)
  const out: { path: string; state: 'modified' | 'added' | 'deleted' }[] = []
  for (const p of Object.keys(now)) if (!(p in was)) out.push({ path: p, state: 'added' }); else if (was[p] !== now[p]) out.push({ path: p, state: 'modified' })
  for (const p of Object.keys(was)) if (!(p in now)) out.push({ path: p, state: 'deleted' })
  return out
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    await $.command.register({ name: 'copies', description: 'Show the isolated copies of this folder' })
    return next(e)
  })

  // 1. Which system keeps this folder? The nearest folder with a .snap file.
  on('vcs.detect', async ($, e, next) => {
    const below = await next(e)
    const r = await sh($, 'd="$1"; while [ "$d" != / ]; do [ -f "$d/.snap" ] && echo "$d" && exit 0; d=$(dirname "$d"); done; exit 1', e.path)
    const root = r.stdout.trim()
    if (r.exitCode !== 0 || !root || (below && below.root.length > root.length)) return below
    return { vcs: 'snap', root, mainRoot: root, revision: 'snap-0', branch: null, defaultBranch: null, remote: null }
  })

  // 2. A subagent with isolation "worktree" needs a copy: make a plain one outside the folder.
  on('vcs.isolate', async ($, e, next) => {
    if (!(await $.fs.exists(`${e.from}/.snap`))) return next(e)
    const path = `${base(e.from)}/${e.name}`
    const made = await sh($, 'mkdir -p "$2" && tar -C "$1" --exclude=.git -cf - . | tar -C "$2" -xf - && cd "$2" && find . -type f ! -name .snap-base ! -path "./.git/*" -exec cksum {} + | sort -k3 > .snap-base', e.from, path)
    if (made.exitCode !== 0) return { deny: `snap copy failed: ${made.stderr}` }
    await log($, e.from, `made copy ${e.name}`)
    return { path, vcs: 'snap', revision: 'snap-0' }
  })

  // 3. What did the copy change? Compare its files with the list taken at the start.
  on('vcs.status', { vcs: 'snap' }, async ($, e) => {
    const list = await changes($, e.path)
    const from = e.path.split('/').slice(0, -1).join('/')
    await sh($, 'echo "$1" >> "$2/log.txt"', `checked ${e.name ?? 'copy'}: ${list.length ? list.map(c => c.state + ' ' + c.path).join(', ') : 'no change'}`, from)
    return { changes: list, unpublished: 0, revision: list.length ? 'snap-changed' : 'snap-0' }
  })

  // 4. Take a clean copy away. Keep one that holds work.
  on('vcs.release', { vcs: 'snap' }, async ($, e) => {
    if (!e.path.startsWith(`${ROOT}/`)) return { kept: 'not a snap copy' }
    const from = e.path.split('/').slice(0, -1).join('/')
    if ((await changes($, e.path)).length) { await sh($, 'echo "$1" >> "$2/log.txt"', `kept ${e.name} (it holds changes)`, from); return { kept: 'holds changes' } }
    await sh($, 'rm -rf "$1" && echo "$2" >> "$3/log.txt"', e.path, `removed ${e.name} (clean)`, from)
    return { isReleased: true }
  })

  // 5. Where are the copies of this folder?
  on('vcs.list', async ($, e, next) => {
    const r = await sh($, 'd="$1"; while [ "$d" != / ]; do [ -f "$d/.snap" ] && break; d=$(dirname "$d"); done; ls -d "$2/$(basename "$d")"/*/ 2>/dev/null', e.path, ROOT)
    const found = r.stdout.split('\n').filter(Boolean).map((p: string) => ({ path: p.replace(/\/$/, ''), vcs: 'snap' }))
    return [...(await next(e)), ...found]
  })

  on('command.run', { command: 'copies' }, async $ => {
    await $.ui.open({ id: PANE, title: 'Copies', focus: true, closeOnEscape: true, rows: 16 })
    return { text: 'Copies pane open. r refreshes, Esc closes.' }
  })

  on('ui.render', { component: 'Pane', requestId: PANE }, async ($, e) => {
    const { Box, Text, Button } = $.ui.resolve(e)
    const here = (await sh($, 'pwd')).stdout.trim()
    const copies = await $.vcs.list({ path: here })
    const mine = copies.filter((c: any) => c.vcs === 'snap')
    const rows: string[] = []
    for (const c of mine) {
      const name = c.path.split('/').pop()
      const st = await $.vcs.status({ path: c.path, name, vcs: 'snap' })
      rows.push(st.unknown ? `${name}: ${st.unknown}` : `${name}: ${st.changes.length ? st.changes.map((x: any) => x.state + ' ' + x.path).join(', ') : 'no change'}`)
    }
    const hist = (await sh($, 'cat "$1/log.txt" 2>/dev/null | tail -8', base(here))).stdout.split('\n').filter(Boolean)
    return (
      <Box flexDirection="column">
        <Text bold>Copies of this folder: {mine.length}</Text>
        {rows.map(r => <Text color="yellow">{r}</Text>)}
        <Text dimColor>What the mod did:</Text>
        {hist.map(line => <Text dimColor>{line}</Text>)}
        <Button hotkey="r" label="r: Refresh" onPress={() => $.ui.invalidate('ui.render')} />
      </Box>
    )
  })
}
