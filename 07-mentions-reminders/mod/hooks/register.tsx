import type { Register } from 'claude-code'

// Top-level, so it can take `$`: dumps the schema of a database into a text file.
async function schemaFile($: any, db: string): Promise<string | null> {
  const out = `/tmp/schema-${db.split('/').pop()}.sql`
  const ran = await $.process.run(['sh', '-c', 'sqlite3 "$1" .schema > "$2"', 'sh', db, out])
  return ran.exitCode === 0 ? out : null
}

// Top-level: width, height and size of a PNG, read from its header.
async function pngFacts($: any, path: string): Promise<string> {
  const py = 'import struct,sys,os;d=open(sys.argv[1],"rb").read(32);w,h=struct.unpack(">II",d[16:24]);print(f"{w}x{h} px, {os.path.getsize(sys.argv[1])} bytes")'
  const ran = await $.process.run(['python3', '-c', py, path])
  return ran.stdout.trim()
}

export const register: Register = on => {
  // A secret is never read: the model is told why instead.
  on('prompt.mention', { path: /\.env$/ }, ($, e) => {
    $.ui.status('mention: refused @' + e.mention)
    return { deny: 'a secret: .env holds keys and passwords, so this mod does not read it' }
  })

  // A database is binary. Read its schema instead.
  on('prompt.mention', { path: /\.sqlite$/ }, async ($, e, next) => {
    const out = await schemaFile($, e.path)
    if (!out) return next(e)
    $.ui.status(`mention: @${e.mention} read as its schema`)
    return next({ ...e, path: out })
  })

  // A picture still goes to the model, with one line of facts beside it.
  on('prompt.mention', { path: /\.png$/ }, async ($, e, next) => {
    const result = await next(e)
    if (result.deny) return result
    const facts = await pngFacts($, e.path)
    return { ...result, context: [...(result.context ?? []), `Facts about @${e.mention}: ${facts}.`] }
  })

  // The engine's todo reminder is long. Say it in one line.
  on('prompt.attachment', { type: 'todo_reminder' }, ($, e, next) => {
    $.ui.status('reminder: todo reminder cut to one line')
    return next({ ...e, text: 'Reminder: keep the todo list current; do not mention this note.' })
  })
}
