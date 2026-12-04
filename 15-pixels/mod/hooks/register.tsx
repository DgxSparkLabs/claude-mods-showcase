import type { Register } from 'claude-code'

const DAYS = 60
const NONE = 0x01000000
const PALETTE = [0x58a6ff, 0xf778ba, 0x56d364] // one color per author (by hash)
const BLOCKS = [0x2581, 0x2582, 0x2583, 0x2584, 0x2585, 0x2586, 0x2587, 0x2588]

type Commit = { day: number; author: number; hash: number }

// Plain helpers (no `$`): a small string hash, and one word of a Raster cell.
function hash(s: string): number {
  let h = 2166136261
  for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619)
  return h >>> 0
}

// Top-level, so it can take `$`: the commit graph, one entry per commit, from `git log` run as a tool.
// Empty when the folder is not a repository. `$.tool.call` runs Bash as the mod.
async function commits($: any): Promise<Commit[]> {
  try {
    const r: any = await $.tool.call({ tool: 'Bash', command: "git log --format='%H %an %at' -n 400" })
    const out = String(r?.text ?? r?.result?.stdout ?? r?.result ?? '')
    const now = Date.now() / 1000
    return out.trim().split('\n').filter(l => /^[0-9a-f]{40} /.test(l)).map(l => {
      const [sha, author, at] = l.split(' ')
      return { day: Math.floor((now - Number(at)) / 86400), author: hash(author) % PALETTE.length, hash: hash(sha) }
    }).filter(c => c.day >= 0 && c.day < DAYS)
  } catch { return [] }
}

// Commits per day, oldest first, so the strip reads left to right like a calendar.
function perDay(list: Commit[]): number[] {
  const n = new Array(DAYS).fill(0)
  for (const c of list) n[DAYS - 1 - c.day]++
  return n
}

// Raster cells: [code point, foreground, background] as three little-endian u32 per cell.
function pack(words: number[]): string {
  return new Uint8Array(Uint32Array.from(words).buffer).toBase64()
}

// The strip above the prompt: one column per day, height = commits that day. `blink` lights today's column.
function strip(counts: number[], blink: boolean): string {
  const top = Math.max(1, ...counts)
  const words: number[] = []
  counts.forEach((c, i) => {
    const level = c === 0 ? 0 : Math.max(1, Math.ceil((c / top) * 8))
    const today = i === DAYS - 1 && blink
    words.push(level === 0 ? 0x00b7 : BLOCKS[level - 1], today ? 0xffffff : c === 0 ? 0x484f58 : 0x3fb950, NONE)
  })
  return pack(words)
}

// Conway's Life on a torus. Each cell holds 0 (dead) or a color index + 1, and a newborn takes the color most of its parents have.
function step(g: Uint8Array, w: number, h: number): Uint8Array {
  const out = new Uint8Array(w * h)
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      let n = 0
      const votes = [0, 0, 0, 0]
      for (let dy = -1; dy <= 1; dy++) {
        for (let dx = -1; dx <= 1; dx++) {
          if (!dx && !dy) continue
          const v = g[((y + dy + h) % h) * w + ((x + dx + w) % w)]
          if (v) { n++; votes[v]++ }
        }
      }
      const me = g[y * w + x]
      if (me && (n === 2 || n === 3)) out[y * w + x] = me
      else if (!me && n === 3) out[y * w + x] = votes.indexOf(Math.max(...votes.slice(1))) || 1
    }
  }
  return out
}

// Seed: every commit stamps a five-cell R-pentomino, placed by its age (x) and its hash (y), in its author's color.
function seed(list: Commit[], w: number, h: number): Uint8Array {
  const g = new Uint8Array(w * h)
  const shape = [[1, 0], [2, 0], [0, 1], [1, 1], [1, 2]]
  for (const c of list.slice(0, 40)) {
    const x = Math.floor(((DAYS - 1 - c.day) / DAYS) * (w - 4)) + 1
    const y = (c.hash % Math.max(1, h - 4)) + 1
    for (const [dx, dy] of shape) g[(y + dy) * w + x + dx] = c.author + 1
  }
  return g
}

function live(g: Uint8Array): number { let n = 0; for (const v of g) if (v) n++; return n }

function paint(g: Uint8Array, gen: number): string {
  const words: number[] = []
  for (const v of g) words.push(v ? (gen % 2 ? 0x2022 : 0x2022) : 0x20, v ? PALETTE[v - 1] : NONE, NONE)
  return pack(words)
}

export const register: Register = on => {
  let list: Commit[] = []
  let grid = new Uint8Array(0)
  let size = [0, 0]
  let gen = 0
  let blink = false
  let working = false
  let stop: (() => void) | null = null

  on('session.start', async ($, e, next) => {
    list = await commits($)
    // One timer drives both layers: the Life layer steps, the strip's last column blinks. The Life layer repaints with $.ui.blit, no render pass; the strip is redrawn by a render pass.
    stop = $.clock.every(300, () => {
      // Life steps and today's column blinks only while the model works: the layer moves under the text that moves, and rests when the prompt is idle.
      blink = working ? !blink : false
      // The history may still be written when the session starts (the demo makes it in a second window): look again every two seconds for the first 30 s.
      if (gen < 66 && gen % 4 === 0) commits($).then(l => { if (l.length !== list.length) { list = l; $.ui.invalidate('ui.render') } })
      gen++
      if (size[0] > 0) {
        if (working) grid = step(grid, size[0], size[1])
        if (live(grid) < 30) grid = seed(list, size[0], size[1])
        $.ui.blit({ requestId: 'site:underlay', key: 'life', cells: paint(grid, gen) })
      }
      // A band Raster is redrawn through a render pass: `$.ui.blit` found no mounted Raster under any request id tried for the band.
      if (working) $.ui.invalidate('ui.render')
    })
    return next(e)
  })

  // A new commit changes the strip: read the history again after each turn and redraw.
  on('prompt.submit', async ($, e, next) => {
    working = true
    return next(e)
  })

  on('turn.complete', async ($, e, next) => {
    working = false
    list = await commits($)
    $.ui.invalidate('ui.render')
    return next(e)
  })

  on('ui.render', { component: 'Underlay' }, async ($, e) => {
    const { Box, Raster } = $.ui.resolve(e) as any
    const p: any = e.props
    const w = Math.min(512, p.columns), rows = Math.min(256, p.rows)
    if (size[0] !== w || size[1] !== rows) { size = [w, rows]; grid = seed(list, w, rows) }
    return (
      <Box>
        <Raster key="life" columns={w} rows={rows} cells={paint(grid, gen)} />
      </Box>
    )
  })

  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    if ((e.props as any).hasSurvey || list.length === 0) return next(e)
    const { Box, Text, Raster } = $.ui.resolve(e) as any
    return (
      <Box>
        <Text dimColor>commits/day, 60 days </Text>
        <Raster key="strip" columns={DAYS} rows={1} cells={strip(perDay(list), blink)} />
        <Text dimColor> {list.length} commits</Text>
      </Box>
    )
  })
}
