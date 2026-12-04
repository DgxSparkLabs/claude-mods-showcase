import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

// What the turn is doing now, the turn's speed, the last unanswered question, and the upsells we declined.
const doing = atom({ plugin: 'honest-chrome', key: 'doing' } as const, '')
const rate = atom({ plugin: 'honest-chrome', key: 'rate' } as const, '')
const asked = atom({ plugin: 'honest-chrome', key: 'asked' } as const, '')
const declined = atom({ plugin: 'honest-chrome', key: 'declined' } as const, 0)

const base = (p: string) => p.split('/').pop() ?? p

// Top-level, so it can take `$`: three facts about the repo, read from the repo itself.
let seen: { branch: string; todos: string; test: string } | null = null
async function facts($: any): Promise<{ branch: string; todos: string; test: string }> {
  try { seen = await look($) } catch { /* an aborted run keeps the last facts */ }
  return seen ?? { branch: '...', todos: '...', test: '...' }
}
async function look($: any): Promise<{ branch: string; todos: string; test: string }> {
  const run = async (cmd: string) => String((await $.process.run(['sh', '-c', cmd])).stdout ?? '').trim()
  const branch = (await run('git branch --show-current || true')) || 'no commits'
  const todos = (await run('grep -rn TODO --include=*.py . | wc -l')) || '0'
  const failed = await run('cat .pytest_cache/v/cache/lastfailed 2>/dev/null | grep -c "::"')
  const test = Number(failed) > 0 ? `${failed} failed in the last run` : 'last run passed'
  return { branch, todos, test }
}

export const register: Register = on => {
  on('turn.start', async ($, e, next) => {
    await update($, doing, () => '')
    return next(e)
  })

  // The spinner word is the real step: which file is read, which command runs.
  on('tool.call', { tool: 'Read' }, async ($, e, next) => {
    await update($, doing, () => `reading ${base(String((e as any).file_path ?? ''))}`)
    $.ui.invalidate('ui.render')
    return next(e)
  }).catch(($, e, next) => next(e))
  on('tool.call', { tool: 'Bash' }, async ($, e, next) => {
    const cmd = String((e as any).command ?? '').split(/\s+/).slice(0, 3).join(' ')
    await update($, doing, () => `running ${cmd}`)
    $.ui.invalidate('ui.render')
    return next(e)
  }).catch(($, e, next) => next(e))

  on('ui.render', { component: 'Spinner' }, async ($, e, next) => {
    const d = await read($, doing)
    if (!d) return next(e)
    return next({ ...e, props: { ...e.props, message: d, suffix: '...' } })
  })

  // At the end of a turn: tokens per second, and the last question the model asked.
  on('turn.complete', async ($, e, next) => {
    const out = e.usage?.output_tokens ?? 0
    const secs = Math.max(1, e.durationMs / 1000)
    await update($, rate, () => `${out} tokens, ${(out / secs).toFixed(1)} tok/s`)
    const asks = (e.answer.match(/[^.?!\n]*\?/g) ?? []).map(s => s.trim()).filter(Boolean)
    if (asks.length) {
      const q = asks[asks.length - 1] ?? ''
      await update($, asked, () => q)
      // Kept in the repo, so the next session's empty box can show it.
      await $.process.run(['sh', '-c', 'printf %s "$1" > .chrome-asked', 'sh', q]).catch(() => null)
    }
    $.ui.invalidate('ui.render')
    $.ui.invalidate('ui.render')
    return next(e)
  })

  on('ui.render', { component: 'TurnDuration' }, async ($, e, next) => {
    const r = await read($, rate)
    return next({ ...e, props: { ...e.props, word: r ? `${r} | done` : e.props.word } })
  })

  // The empty box of a new session shows the last question that got no answer, kept in .chrome-asked.
  on('ui.render', { component: 'Placeholder' }, async ($, e, next) => {
    const kept = await $.process.run(['sh', '-c', 'cat .chrome-asked 2>/dev/null']).catch(() => null)
    const q = (await read($, asked)) || String(kept?.stdout ?? '').trim()
    return next({ ...e, props: { ...e.props, text: q ? `Unanswered: ${q}` : 'Nothing is waiting on you.' } })
  })

  // The logo is replaced by three facts about the repo.
  on('ui.render', { component: 'Welcome' }, async ($, e) => {
    const { Box, Text } = $.ui.resolve(e)
    const f = await facts($)
    return (
      <Box flexDirection="column" borderStyle="round" borderColor="cyan" paddingX={1}>
        <Text bold color="cyan">This repo, right now</Text>
        <Text>branch: {f.branch}</Text>
        <Text>open TODOs: {f.todos}</Text>
        <Text>tests: {f.test}</Text>
      </Box>
    )
  })

  // Our own tip under the spinner.
  on('ui.tip', async () => ({ id: 'chrome.tip', label: 'Chrome', text: 'This line is written by a mod, from the repo and the turn.' }))

  // Upsells are declined, and counted; the count shows in the hint line.
  on('ui.offer', { kind: 'upsell' }, async $ => {
    await update($, declined, n => n + 1)
    $.ui.invalidate('ui.render')
    return { isShown: false }
  })
  on('ui.render', { component: 'PromptHint' }, async ($, e, next) => {
    const n = await read($, declined)
    return next({ ...e, props: { ...e.props, tail: n > 0 ? `upsells declined: ${n}` : 'upsells: declined' } })
  })
}
