import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'
import type { Change } from '../types'

const PANE = 'keepfiles'
const changes = atom({ plugin: 'keepfiles', key: 'changes' } as const, [] as Change[], { shape: 'changes-1' })
const picked = atom({ plugin: 'keepfiles', key: 'picked' } as const, '')

// Top-level, so it can take `$`: the text of a file, or null when it is not there yet.
async function textOf($: any, path: string): Promise<string | null> {
  try { return await $.fs.read(path) } catch { return null }
}

// Counts lines added and removed between two texts (lines as a multiset: enough for a one-line summary).
function count(before: string | null, after: string) {
  const a = (before ?? '').split('\n'), b = after.split('\n')
  const seen = new Map<string, number>()
  for (const l of a) seen.set(l, (seen.get(l) ?? 0) + 1)
  let added = 0
  for (const l of b) { const n = seen.get(l) ?? 0; if (n > 0) seen.set(l, n - 1); else added++ }
  let removed = 0
  for (const n of seen.values()) removed += n
  return { added, removed }
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    await $.command.register({ name: 'files', description: 'Keep or revert the files the model changed' })
    return next(e)
  })

  on('command.run', { command: 'files' }, async $ => {
    await $.ui.open({ id: PANE, title: 'Changed files', focus: true, closeOnEscape: true, rows: 14 })
    return { text: 'Changed files. A number picks a file, k keeps it, r reverts it, Esc closes.' }
  })

  // A new turn starts a new list.
  on('turn.start', async ($, e, next) => {
    if (e.agentId === undefined) await update($, changes, () => [])
    return next(e)
  })

  // Before an Edit or Write runs, keep a copy of the file as it is now (the first time in the turn).
  on('tool.call', { tool: ['Edit', 'Write', 'MultiEdit'] }, async ($, e, next) => {
    const path: string = e.file_path
    const before = await textOf($, path)
    const ran = await next(e)
    const after = await textOf($, path)
    if (after !== null) {
      await update($, changes, list => {
        const old = list.find(c => c.path === path)
        if (old) return list.map(c => (c === old ? { ...c, after } : c))
        return [...list, { path, before, after, status: 'kept' as const }]
      })
      $.ui.invalidate('ui.render')
    }
    return ran
  })

  on('ui.render', { component: 'Pane', requestId: PANE }, async ($, e) => {
    const { Box, Text, Button } = $.ui.resolve(e)
    const list = await read($, changes)
    const sel = await read($, picked)
    const name = (p: string) => p.replace(/^.*\/demo-[^/]+\//, '')
    return (
      <Box flexDirection="column">
        <Text dimColor>{list.length} files changed this turn. Number picks, k keeps, r reverts.</Text>
        {list.length === 0 && <Text dimColor>Nothing changed yet.</Text>}
        {list.map((c, i) => {
          const d = count(c.before, c.after)
          const mark = c.status === 'reverted' ? 'REVERTED' : 'kept    '
          const cur = c.path === sel ? '>' : ' '
          return (
            <Button key={c.path} plain hotkey={String(i + 1)}
              label={`${cur} ${i + 1}  ${name(c.path).padEnd(21)} +${d.added} -${d.removed}   ${mark}`}
              onPress={() => update($, picked, () => c.path)} />
          )
        })}
        <Button key="keep" hotkey="k" label="k: Keep the picked file"
          onPress={async () => {
            const cur = await read($, picked)
            await update($, changes, l => l.map(c => (c.path === cur ? { ...c, status: 'kept' as const } : c)))
            $.ui.toast('Kept')
          }} />
        <Button key="revert" hotkey="r" label="r: Revert the picked file"
          onPress={async () => {
            const cur = await read($, picked)
            const c = (await read($, changes)).find(x => x.path === cur)
            if (!c || c.before === null) return $.ui.toast('Nothing to revert')
            await $.fs.write(c.path, c.before)
            await update($, changes, l => l.map(x => (x.path === cur ? { ...x, status: 'reverted' as const } : x)))
            $.ui.toast(`Reverted ${name(c.path)}`)
          }} />
      </Box>
    )
  })
}
