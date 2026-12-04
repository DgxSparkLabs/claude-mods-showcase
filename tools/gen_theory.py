"""Writes docs/how-mods-work.svg: the theory of a Claude Code mod, in the style of docs/capability-map.svg."""
import html, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SANS = 'system-ui,-apple-system,Segoe UI,Helvetica,Arial,sans-serif'; MONO = 'ui-monospace,Menlo,Consolas,monospace'
BLUE, GREEN, GREY, PURPLE, ORANGE, RED = '#5ec8ff', '#9be37f', '#3b4a66', '#d9a0ff', '#ffb454', '#ff7b72'
TX, DIM = '#e8edf7', '#9fb0cc'
o = []
def T(x, y, t, size=14, fill=DIM, font=SANS, bold=False, anchor='start'):
    o.append('<text x="%s" y="%s" font-family="%s" font-size="%s" fill="%s"%s text-anchor="%s" xml:space="preserve" style="white-space:pre">%s</text>' % (
        x, y, font, size, fill, ' font-weight="700"' if bold else '', anchor, html.escape(t, quote=False)))
def B(x, y, w, h, stroke=BLUE, fill='#1a2233', rx=8, sw=1.5, dash=''):
    o.append('<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="%s" stroke="%s" stroke-width="%s"%s/>' % (
        x, y, w, h, rx, fill, stroke, sw, ' stroke-dasharray="%s"' % dash if dash else ''))
def A(x1, y1, x2, y2, c=ORANGE, dash=''):
    o.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="2.5" marker-end="url(#a)"%s/>' % (
        x1, y1, x2, y2, c, ' stroke-dasharray="%s"' % dash if dash else ''))
def H(y, n, title):
    o.append('<circle cx="46" cy="%d" r="15" fill="%s"/>' % (y - 6, ORANGE))
    T(46, y - 1, str(n), 16, '#0f1420', bold=True, anchor='middle'); T(72, y, title, 22, TX, bold=True)
W, HT = 1200, 1800
T(30, 44, 'How a Claude Code mod works', 30, TX, bold=True)
T(30, 70, 'A mod is a small TypeScript module that runs inside Claude Code. Two directions, one chain, three shelves of memory.', 16, DIM)

# 1 two directions
y0 = 118; H(y0, 1, 'Two directions: the engine calls the mod, the mod calls the engine')
B(40, y0 + 24, 300, 190, BLUE); T(56, y0 + 52, 'Claude Code (the engine)', 17, TX, bold=True)
for i, t in enumerate(['prompts, tool calls, results', 'permission asks, the screen', 'the session and its files']): T(56, y0 + 82 + 22 * i, t, 14)
B(860, y0 + 24, 300, 190, GREEN); T(876, y0 + 52, 'Your mod (one module)', 17, TX, bold=True)
T(876, y0 + 82, 'a function that runs in the', 14); T(876, y0 + 104, 'same process as the session', 14)
T(876, y0 + 136, 'export const register =', 13, TX, MONO)
T(876, y0 + 155, '  (on, options) => { ... }', 13, TX, MONO)
T(876, y0 + 178, 'options: the settings a person gave it', 12, DIM)
A(350, y0 + 80, 850, y0 + 80, ORANGE)
T(600, y0 + 62, 'hooks: Claude Code calls the mod', 16, ORANGE, bold=True, anchor='middle')
T(600, y0 + 104, 'on(event, matcher?, hook)', 15, TX, MONO, anchor='middle')
T(600, y0 + 124, "e.g. on('tool.call', { tool: 'Bash' }, hook): the matcher picks which ones", 12, DIM, anchor='middle')
A(850, y0 + 168, 350, y0 + 168, BLUE)
T(600, y0 + 150, '$: the mod calls Claude Code', 16, BLUE, bold=True, anchor='middle')
T(600, y0 + 196, '$.state  $.store  $.ui  $.session  ...', 15, TX, MONO, anchor='middle')

# 2 chain
y1 = 392; H(y1, 2, 'A hook is a link in a chain: ($, e, next)')
cx = [40, 290, 540]; names = ['Mod A', 'Mod B', 'Mod C']
T(40, y1 + 36, 'event e in', 14, DIM)
for i, x in enumerate(cx):
    B(x, y1 + 44, 200, 74, GREEN); T(x + 12, y1 + 70, names[i], 16, TX, bold=True)
    T(x + 12, y1 + 96, 'hook($, e, next)', 14, DIM, MONO)
    if i < 2: A(x + 202, y1 + 81, cx[i + 1] - 2, y1 + 81)
    T(x + 100, y1 + 138, ['runs first', 'then', 'then'][i], 13, ORANGE, anchor='middle')
A(742, y1 + 81, 808, y1 + 81)
B(810, y1 + 44, 350, 74, BLUE); T(824, y1 + 70, "The engine's own behaviour", 16, TX, bold=True); T(824, y1 + 96, 'what Claude Code does with no mod', 14, DIM)
T(300, y1 + 36, 'next(e) hands e on, and the answer comes back up the chain', 14, ORANGE, anchor='start')
T(40, y1 + 162, 'The chain order decides who runs first. What a hook does with next gives three powers:', 15, TX, bold=True)
cards = [('Watch', GREEN, ['const r = await next(e)', 'log(e, r)', 'return r'], 'Look at it. Change nothing.'),
         ('Change', ORANGE, ['next({ ...e, x })', '// or edit the result', 'return changed'], 'Pass on a different e,', 'or return a different result.'),
         ('Replace', RED, ['// never call next', 'return myAnswer'], 'Answer in place of the engine;', 'later mods never see it.')]
for i, (t, c, code, *desc) in enumerate(cards):
    x = 40 + i * 380; B(x, y1 + 178, 360, 150, c); T(x + 14, y1 + 205, t, 17, c, bold=True)
    for j, l in enumerate(code): T(x + 14, y1 + 232 + 19 * j, l, 13, TX, MONO)
    for j, l in enumerate(desc): T(x + 14, y1 + 296 + 17 * j, l, 13, DIM)

# 3 drawing
y2 = 770; H(y2, 3, 'Drawing: a ui.render hook returns building blocks for a screen spot')
B(40, y2 + 24, 480, 196, GREEN); T(56, y2 + 50, 'ui.render hook', 16, TX, bold=True)
for i, l in enumerate(['on("ui.render", { component: "Pane" },', '  async ($, e, next) => {', '    const { Box, Text, Button } = $.ui.resolve(e)', '    return <Box><Text>Hello</Text>', '      <Button>Keep</Button></Box>', '  })']):
    T(56, y2 + 76 + 19 * i, l, 12, TX, MONO)
A(530, y2 + 120, 640, y2 + 120)
T(585, y2 + 108, 'a tree', 13, ORANGE, anchor='middle')
B(650, y2 + 24, 510, 196, PURPLE, fill='#0b0f18'); T(666, y2 + 50, 'A spot on the screen (pane, band, message, ...)', 14, DIM)
B(690, y2 + 70, 430, 124, BLUE, rx=6); T(702, y2 + 92, 'Box', 12, BLUE, MONO)
T(702, y2 + 126, 'Hello', 18, TX, bold=True)
B(702, y2 + 148, 110, 34, GREEN, fill='#0b0f18', rx=6); T(757, y2 + 170, '[ Keep ]', 14, TX, MONO, anchor='middle')
T(830, y2 + 170, 'Text, Button, Input ...', 12, DIM)

# 4 memory
y3 = 1036; H(y3, 4, 'Memory: three shelves, three lifetimes')
shelves = [('module variables', 'let n = 0', 'lost on every reload', GREY, RED),
           ('$.state', '$.state.get / set, or atom()', 'survives a hot reload, per session', BLUE, ORANGE),
           ('$.store', '$.store.get / set / delete / keys', 'survives across sessions, on disk', GREEN, GREEN)]
for i, (t, code, life, c, lc) in enumerate(shelves):
    x = 40 + i * 380; B(x, y3 + 24, 360, 110, c); T(x + 14, y3 + 52, t, 17, TX, bold=True)
    T(x + 14, y3 + 78, code, 14, DIM, MONO); T(x + 14, y3 + 112, life, 15, lc, bold=True)
T(40, y3 + 164, 'Left to right: the further right, the longer it lives. Pick the shelf by how long the value must last.', 14, DIM)
# lifetime bar
B(40, y3 + 176, 1120, 10, GREY, fill='#0b0f18', rx=5, sw=1)
o.append('<rect x="42" y="%d" width="300" height="6" rx="3" fill="%s"/>' % (y3 + 178, RED))
o.append('<rect x="342" y="%d" width="400" height="6" rx="3" fill="%s"/>' % (y3 + 178, ORANGE))
o.append('<rect x="742" y="%d" width="416" height="6" rx="3" fill="%s"/>' % (y3 + 178, GREEN))

# 5 files
y4 = 1276; H(y4, 5, 'Files: a mod is a plugin folder')
B(40, y4 + 24, 540, 250, BLUE)
tree = [('my-mod/', ''), ('  .claude-plugin/plugin.json', 'name, version, settings'), ('  hooks/hooks.json', '{"modules": ["./register.tsx"]}'),
        ('  hooks/register.tsx', 'the module: on(...) calls'), ('  types/index.d.ts', 'types for $.state (optional)'),
        ('  tsconfig.json', 'editor settings (optional)'), ('  .claude-plugin/types/', 'Claude Code writes it on load')]
for i, (f, n) in enumerate(tree):
    T(56, y4 + 54 + 28 * i, f, 14, TX, MONO); T(310, y4 + 54 + 28 * i, n, 13, DIM)
B(620, y4 + 24, 540, 250, GREEN); T(636, y4 + 52, 'How it loads', 17, TX, bold=True)
T(636, y4 + 82, 'claude --plugin-dir ./my-mod', 15, TX, MONO)
for i, l in enumerate(['Claude Code reads the folder and runs register.', 'Check it first: claude plugin validate ./my-mod', 'Save a file: the module reloads by itself (hot reload).', 'Timers stop and register runs again;', '$.state stays, module variables are lost.', 'Types: .claude-plugin/types/ (git ignores it).']):
    T(636, y4 + 114 + 24 * i, l, 14, DIM)

# 6 trust
y5 = 1590; H(y5, 6, 'Trust: installing a mod is full trust')
B(40, y5 + 24, 1120, 150, RED)
for i, l in enumerate(['A mod runs inside the session process, in the same process as Claude Code.', 'It sees, and can rewrite, your prompts, tool calls, results and the screen.',
                       'So install only mods you have read or trust, the same as running a program.']):
    T(60, y5 + 56 + 26 * i, l, 16, TX)
T(60, y5 + 150, 'Early access: hook and $ names change between Claude Code versions. Check the version of each demo.', 14, ORANGE, bold=True)

head = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" role="img" aria-label="How a Claude Code mod works: hooks, the chain, drawing, memory, files and trust">'
        '<title>How a Claude Code mod works</title><defs><marker id="a" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#ffb454"/></marker></defs>'
        '<rect x="0" y="0" width="%d" height="%d" fill="#0f1420"/>\n') % (W, HT, W, HT, W, HT)
open(R + '/docs/how-mods-work.svg', 'w').write(head + '\n'.join(o) + '\n</svg>\n')
