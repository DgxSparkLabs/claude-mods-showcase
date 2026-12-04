import type { Hook, Register } from 'claude-code'

type Dollar = Parameters<Hook<'turn.complete'>>[0]
type Todo = { where: string; text: string }

// Placeholder-style keys: sk-..., pk-..., ghp_..., AKIA... followed by a long token.
const SECRET = /\b(?:sk|pk|ghp|AKIA)[-_]?[A-Za-z0-9_-]{8,}/g

// Reads the open TODO comments in the repo: file, line and text.
async function readTodos($: Dollar): Promise<Todo[]> {
  const ran = await $.process.run(['sh', '-c', 'grep -rn "TODO:" --include=*.py . | sed "s#^\\./##" | sort'])
  const rows: Todo[] = []
  for (const line of String(ran.stdout ?? '').split('\n')) {
    const m = /^([^:]+:\d+):.*TODO:\s*(.*)$/.exec(line)
    if (m) rows.push({ where: m[1] ?? '', text: m[2] ?? '' })
  }
  return rows
}

// Marks each secret-looking run in the draft: red, bold, with a note after it.
function secretRuns(text: string) {
  return [...text.matchAll(SECRET)].flatMap(m => {
    const start = m.index ?? 0
    const end = start + m[0].length
    return [
      { start, end, color: 'red', bold: true, underline: true },
      { start: end, end, virtualText: '  <- this looks like a secret', color: 'red', dimColor: true },
    ]
  })
}

export const register: Register = on => {
  // Paint the draft after every edit, before it is a prompt.
  on('prompt.edit', async ($, e, next) => {
    const box = await next(e)
    const decorations = secretRuns(box.text)
    void $.prompt.paint({ text: box.text, decorations })
    return { ...box, decorations }
  })

  // Typeahead: "#" opens rows of open TODOs; taking a row writes file and line.
  on('prompt.autocomplete', { token: /^#/ }, async ($, e, next) => {
    const before = await next(e)
    const todos = await readTodos($)
    const rows = todos.map((t, i) => ({
      text: `${t.where} (${t.text})`,
      label: `#${i + 1}  ${t.where}`,
      description: t.text,
    }))
    return { suggestions: [...before.suggestions, ...rows] }
  })

  // A secret never reaches the model: the submitted text is rewritten with a placeholder.
  on('prompt.submit', async ($, e, next) => {
    if (!new RegExp(SECRET.source).test(e.text)) return next(e)
    $.ui.status('a secret in the draft was replaced')
    return next({ ...e, text: e.text.replace(SECRET, '<secret removed>') })
  }).catch(($, e, next) => (next.called ? next(e) : { drop: 'the secret check failed' }))

  // The engine guesses the next prompt after a turn; the mod swaps in the next open TODO.
  on('prompt.suggest', { origin: { kind: 'suggestion' } }, async ($, e, next) => {
    const todo = (await readTodos($))[1]
    if (!todo) return next(e)
    return next({ ...e, text: `Fix the TODO at ${todo.where}: ${todo.text}` })
  })
}
