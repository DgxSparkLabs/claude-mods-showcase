import type { Register } from 'claude-code'

const PANE = 'qr'
// Version 1 to 4, error correction level L, one block each: [data bytes, error-correction bytes].
const CAP: any[] = [[19, 7], [34, 10], [55, 15], [80, 20]]
const NONE = 0x01000000
const QUIET = 3

type Shown = { url: string; version: number; size: number; ecc: number; ms: number; cells: string; cols: number; rows: number; err: string }

// ---- Reed-Solomon in WebAssembly (the 606-byte module in mod/wasm/rs.wasm) ----
let rs: any = null

// Top-level, so it can take `$`: compiles the module once, writes the data bytes into its memory, reads the check bytes back.
async function eccBytes($: any, data: number[], eccLen: number): Promise<number[]> {
  if (!rs) {
    const module = await $.wasm.compile('../wasm/rs.wasm')
    rs = (await WebAssembly.instantiate(module, {})).exports
  }
  new Uint8Array(rs.memory.buffer, 2048, data.length).set(data)
  rs.ecc(2048, data.length, eccLen, 4096)
  return Array.from(new Uint8Array(rs.memory.buffer, 4096, eccLen))
}

// ---- The rest of a QR code is plain code: bits, a matrix, a mask ----
function bytesOf(text: string): number[] { return Array.from(new TextEncoder().encode(text)) }

function dataWords(bytes: number[], total: number): number[] {
  const bits: number[] = []
  const put = (v: number, n: number) => { for (let i = n - 1; i >= 0; i--) bits.push((v >> i) & 1) }
  put(0b0100, 4); put(bytes.length, 8)
  for (const b of bytes) put(b, 8)
  for (let i = 0; i < 4 && bits.length < total * 8; i++) bits.push(0)
  while (bits.length % 8) bits.push(0)
  const out: number[] = []
  for (let i = 0; i < bits.length; i += 8) out.push(parseInt(bits.slice(i, i + 8).join(''), 2))
  for (let pad = 0xec; out.length < total; pad ^= 0xec ^ 0x11) out.push(pad)
  return out
}

function formatBits(mask: number): number {
  const data = (1 << 3) | mask // level L is 01
  let rem = data
  for (let i = 0; i < 10; i++) rem = (rem << 1) ^ ((rem >> 9) * 0x537)
  return ((data << 10) | rem) ^ 0x5412
}

function maskOn(m: number, x: number, y: number): boolean {
  switch (m) {
    case 0: return (x + y) % 2 === 0
    case 1: return y % 2 === 0
    case 2: return x % 3 === 0
    case 3: return (x + y) % 3 === 0
    case 4: return (Math.floor(x / 3) + Math.floor(y / 2)) % 2 === 0
    case 5: return ((x * y) % 2) + ((x * y) % 3) === 0
    case 6: return ((((x * y) % 2) + ((x * y) % 3)) % 2) === 0
    default: return ((((x + y) % 2) + ((x * y) % 3)) % 2) === 0
  }
}

// The matrix with the function patterns, the data in the zigzag, and one mask. Returns rows of 0/1.
function matrix(version: number, words: number[], mask: number): any[][] {
  const size = 17 + 4 * version
  const m: any[] = Array.from({ length: size }, () => new Array(size).fill(0))
  const fn: any[] = Array.from({ length: size }, () => new Array(size).fill(false))
  const set = (x: number, y: number, v: boolean) => { m[y][x] = v ? 1 : 0; fn[y][x] = true }
  for (let i = 0; i < size; i++) { set(6, i, i % 2 === 0); set(i, 6, i % 2 === 0) }
  for (const c of [[3, 3], [size - 4, 3], [3, size - 4]] as any[]) {
    const cx: number = c[0], cy: number = c[1]
    for (let dy = -4; dy <= 4; dy++) for (let dx = -4; dx <= 4; dx++) {
      const d = Math.max(Math.abs(dx), Math.abs(dy)), x = cx + dx, y = cy + dy
      if (x >= 0 && x < size && y >= 0 && y < size) set(x, y, d !== 2 && d !== 4)
    }
  }
  if (version >= 2) {
    for (let dy = -2; dy <= 2; dy++) for (let dx = -2; dx <= 2; dx++) set(size - 7 + dx, size - 7 + dy, Math.max(Math.abs(dx), Math.abs(dy)) !== 1)
  }
  const fb = formatBits(mask)
  const bit = (i: number) => ((fb >> i) & 1) === 1
  for (let i = 0; i <= 5; i++) set(8, i, bit(i))
  set(8, 7, bit(6)); set(8, 8, bit(7)); set(7, 8, bit(8))
  for (let i = 9; i < 15; i++) set(14 - i, 8, bit(i))
  for (let i = 0; i < 8; i++) set(size - 1 - i, 8, bit(i))
  for (let i = 8; i < 15; i++) set(8, size - 15 + i, bit(i))
  set(8, size - 8, true)
  let k = 0
  for (let right = size - 1; right >= 1; right -= 2) {
    if (right === 6) right = 5
    for (let vert = 0; vert < size; vert++) for (let j = 0; j < 2; j++) {
      const x = right - j, up = ((right + 1) & 2) === 0, y = up ? size - 1 - vert : vert
      if (!fn[y][x] && k < words.length * 8) {
        m[y][x] = ((words[k >> 3] as number) >> (7 - (k & 7))) & 1
        k++
      }
      if (!fn[y][x] && maskOn(mask, x, y)) m[y][x] ^= 1
    }
  }
  return m
}

// The four penalty rules of the standard, simplified; a lower score scans more easily.
function penalty(m: any): number {
  const n = m.length
  let p = 0
  const lines: any[] = []
  for (let i = 0; i < n; i++) { lines.push(m[i]); lines.push(m.map((r: any) => r[i])) }
  for (const l of lines) {
    let run = 1
    for (let i = 1; i <= n; i++) {
      if (i < n && l[i] === l[i - 1]) run++
      else { if (run >= 5) p += 3 + run - 5; run = 1 }
    }
    const s = l.join('')
    for (const pat of ['10111010000', '00001011101']) { let at = s.indexOf(pat); while (at >= 0) { p += 40; at = s.indexOf(pat, at + 1) } }
  }
  for (let y = 0; y < n - 1; y++) for (let x = 0; x < n - 1; x++) if (m[y][x] === m[y][x + 1] && m[y][x] === m[y + 1][x] && m[y][x] === m[y + 1][x + 1]) p += 3
  let dark = 0
  for (const r of m) for (const v of r) dark += v
  p += Math.floor(Math.abs(dark * 20 - n * n * 10) / (n * n)) * 10
  return p
}

// Half blocks: each cell is two modules on top of each other (top = foreground, bottom = background).
function pack(m: any): { cells: string; cols: number; rows: number } {
  const n = m.length + 2 * QUIET
  const at = (x: number, y: number) => (x < QUIET || y < QUIET || x >= n - QUIET || y >= n - QUIET ? 0 : m[y - QUIET][x - QUIET])
  const rows = Math.ceil(n / 2)
  const words: number[] = []
  for (let r = 0; r < rows; r++) for (let x = 0; x < n; x++) {
    words.push(0x2580, at(x, 2 * r) ? 0x000000 : 0xffffff, at(x, 2 * r + 1) ? 0x000000 : 0xffffff)
  }
  return { cells: (new Uint8Array(Uint32Array.from(words).buffer) as any).toBase64(), cols: n, rows }
}

// Top-level, so it can take `$`: text in, picture out. The check bytes come from the WebAssembly module.
async function encode($: any, url: string): Promise<Shown> {
  const bytes = bytesOf(url)
  const v = CAP.findIndex(([d]) => bytes.length + 2 <= d)
  const empty = { url, version: 0, size: 0, ecc: 0, ms: 0, cells: '', cols: 0, rows: 0, err: '' }
  if (v < 0) return { ...empty, err: `${bytes.length} bytes is too long for this demo (most it draws: ${CAP[3][0] - 2})` }
  const t0 = Date.now()
  const [total, eccLen] = CAP[v]
  const words = dataWords(bytes, total).concat(await eccBytes($, dataWords(bytes, total), eccLen))
  let best: any[][] = [], bestScore = Infinity
  for (let mask = 0; mask < 8; mask++) {
    const m = matrix(v + 1, words, mask), s = penalty(m)
    if (s < bestScore) { best = m; bestScore = s }
  }
  const px = pack(best)
  return { ...empty, version: v + 1, size: best.length, ecc: eccLen, ms: Date.now() - t0, ...px }
}

export const register: Register = on => {
  let shown: Shown | null = null

  on('session.start', async ($, e, next) => {
    await $.command.register({ name: 'qr', description: "QR code of this repository's remote (or of the URL you type), no model call" })
    return next(e)
  })

  on('command.run', { command: 'qr' }, async ($, e) => {
    let url = e.args.trim()
    if (!url) {
      // No argument: ask git for the remote. No shell, no model: the engine runs the child and hands back its output.
      const r = await $.process.run(['git', 'remote', 'get-url', 'origin'])
      url = r.exitCode === 0 ? String(r.stdout).trim() : ''
      if (!url) {
        shown = { url: '', version: 0, size: 0, ecc: 0, ms: 0, cells: '', cols: 0, rows: 0, err: 'This folder has no remote called origin. Type /qr and a URL.' }
      }
    }
    if (url) shown = await encode($, url)
    await $.ui.open({ id: PANE, title: 'QR code', focus: true, closeOnEscape: true, rows: 26 })
    return { text: shown?.err ? shown.err : `QR code of ${url}: version ${shown?.version}, ${shown?.size} by ${shown?.size} modules. No model call.` }
  })

  on('ui.render', { component: 'Pane', requestId: PANE }, async ($, e) => {
    const { Box, Text, Raster } = $.ui.resolve(e) as any
    if (!shown) return <Text dimColor>Type /qr</Text>
    if (shown.err) return <Text color="red">{shown.err}</Text>
    return (
      <Box flexDirection="column">
        <Text color="cyan">{shown.url}</Text>
        <Text dimColor>version {shown.version}, {shown.size}x{shown.size} modules, {shown.ecc} check bytes by WebAssembly, {shown.ms} ms, 0 tokens</Text>
        <Raster key="qr" columns={shown.cols} rows={shown.rows} cells={shown.cells} />
        <Text dimColor>Scan it from the screen. Esc closes.</Text>
      </Box>
    )
  })
}
