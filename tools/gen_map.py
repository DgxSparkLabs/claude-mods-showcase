import html, json, sys
import os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, R + "/tools")
import coverage as C
ls = C.read(C.find_type_file())
spots = C.screen_spots(ls); els = C.elements(ls)
SANS = 'system-ui,-apple-system,Segoe UI,Helvetica,Arial,sans-serif'; MONO = 'ui-monospace,Menlo,Consolas,monospace'
BLUE, GREEN, GREY, PURPLE, ORANGE = '#5ec8ff', '#9be37f', '#3b4a66', '#d9a0ff', '#ffb454'
o = []
def T(x, y, t, size, fill, font=SANS, bold=False, anchor='start', extra=''):
    o.append('<text x="%s" y="%s" font-family="%s" font-size="%s" fill="%s"%s text-anchor="%s"%s>%s</text>' % (
        x, y, font, size, fill, ' font-weight="700"' if bold else '', anchor, extra, html.escape(t, quote=False)))
def R_(x, y, w, h, stroke, fill='#1a2233', rx=8, sw=1.5, dash=''):
    o.append('<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="%s" stroke="%s" stroke-width="%s"%s/>' % (
        x, y, w, h, rx, fill, stroke, sw, ' stroke-dasharray="%s"' % dash if dash else ''))
def box(x, y, w, h, title, sub=(), nums='', stroke=BLUE, dash=''):
    R_(x, y, w, h, stroke, dash=dash)
    T(x + 10, y + 22, title, 15, '#e8edf7', bold=True)
    if nums: T(x + w - 10, y + 22, nums, 15, ORANGE, bold=True, anchor='end')
    yy = y + 22 + 17
    for kind, t in sub:
        T(x + 10, yy, t, 12, '#9fb0cc', MONO if kind == 'm' else SANS); yy += 16
def arrow(x1, y1, x2, y2, color=ORANGE):
    o.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="2.5" marker-end="url(#a)"/>' % (x1, y1, x2, y2, color))
W = 1200
# ---- header
T(30, 44, 'What a Claude Code mod can do', 30, '#e8edf7', bold=True)
T(30, 70, 'Every box is something a mod can draw, change or call. Orange numbers are the demo folders; no number means no demo yet.', 16, '#9fb0cc')
# ---- screen
SY = 90
R_(24, SY, 764, 0, '#3b4a66', fill='#0b0f18', rx=12, sw=2); screen_rect = len(o) - 1
T(40, 116, 'A Claude Code screen (terminal, desktop, mobile, VS Code)', 14, '#9fb0cc')
R_(32, 124, 748, 0, PURPLE, fill='none', rx=10, dash='6 5'); dash_rect = len(o) - 1
y = 134
box(40, y, 420, 50, 'Welcome header', [('m', 'Welcome')], '13')
box(472, y, 300, 50, 'Toasts, notices, OS pings', [('m', '$.ui.toast  $.ui.notify')], '14', GREEN)
y += 60
pane_y = y
left = [
 ('Info line under the logo', 'InfoNotice', '13', BLUE, 46),
 ('Your message, drawn your way', 'UserMessage', '12', BLUE, 46),
 ("Claude's reply, drawn your way", 'AssistantMessage', '12', BLUE, 46),
 ('Code blocks', 'CodeBlock', '12', BLUE, 46),
 ('Tool row and result: rewrite, wrap, answer', 'tool.call  ToolUse  ToolResult', '01 12', GREEN, 56),
]
for t, s, n, c, h in left:
    box(40, y, 520, h, t, [('m', s)], n, c); y += h + 8
box(40, y, 256, 46, 'Folded tool runs', [('m', 'ToolGroup')], '12'); box(304, y, 256, 46, 'Live tool progress', [('m', 'ToolProgress')], '12'); y += 54
box(40, y, 256, 46, 'Agent list row', [('m', 'AgentRow')], '20'); box(304, y, 256, 46, 'Command output', [('m', 'CommandOutput')], '09'); y += 54
box(40, y, 520, 46, 'Rows of your own, kept on resume', [('m', '$.session.append name/data  Placed')], '16'); y += 54
box(40, y, 520, 56, 'Question and permission dialogs', [('m', 'tool.check  Ask  AskUserQuestion  $.ui.ask')], '02 03', GREEN); y += 64
box(40, y, 520, 40, 'Spinner words and turn duration', [], '13'); y += 48
pane_h = y - 8 - pane_y
# pane
R_(576, pane_y, 196, pane_h, BLUE)
T(586, pane_y + 22, 'Docked pane', 15, '#e8edf7', bold=True); T(762, pane_y + 22, '10', 15, ORANGE, bold=True, anchor='end')
for i, lab in enumerate(['[ Button ]', '[ Input____ ]', '( Select v )']):
    R_(588, pane_y + 46 + 44 * i, 172, 32, GREY, fill='#0b0f18', rx=6); T(600, pane_y + 68 + 44 * i, lab, 13, '#9fb0cc', MONO)
T(588, pane_y + 210, 'keys, focus,', 13, '#9fb0cc'); T(588, pane_y + 228, 'scroll, press', 13, '#9fb0cc')
T(586, pane_y + pane_h - 12, '$.ui.open  Pane', 12, '#9fb0cc', MONO)
box(40, y, 520, 46, 'Band above the prompt', [('m', 'AbovePrompt  AbovePromptList')], '11')
box(576, y, 196, 46, 'Cell beside it', [('m', 'BesidePrompt')], '11'); y += 54
box(40, y, 520, 86, 'Prompt box: paint, typeahead, fill, suggest', [('m', 'prompt.edit  $.prompt.paint  $.prompt.suggest')], '05', GREEN)
box(576, y, 196, 40, 'Hint and tips', [], '13'); T(586, y + 36, 'PromptHint Placeholder', 11, '#9fb0cc', MONO) if False else None
# hint/mode as two compact boxes
o.pop(); o.pop(); o.pop()  # undo the hint box (rect + 2 texts) to redo compact
box(576, y, 196, 40, 'Hint and tips', [], '13')
box(576, y + 46, 196, 40, 'Mode labels', [], '13')
y += 94
box(40, y, 520, 40, 'Slash commands and /config rows', [], '09')
box(576, y, 196, 40, 'Status line', [], '14'); y += 48
bw = 236
box(40, y, bw, 58, 'Pixels and layers', [('m', 'Underlay  Raster  Image')], '15', PURPLE)
box(40 + bw + 12, y, bw, 58, 'Backdrop behind it all', [('m', 'Backdrop  $.theme  $.audio')], '24', PURPLE)
box(40 + 2 * (bw + 12), y, bw, 58, 'Right-click menu', [('m', 'ContextMenu')], '24', PURPLE); y += 66
dash_h = y - 124 + 2
screen_bottom = 124 + dash_h
o[dash_rect] = o[dash_rect].replace('height="0"', 'height="%d"' % dash_h)
o[screen_rect] = o[screen_rect].replace('height="0"', 'height="%d"' % (screen_bottom + 8 - SY))
panel_h = screen_bottom + 8 - SY
# ---- $ column
R_(804, SY, 372, panel_h, ORANGE, rx=12, sw=2)
T(822, 120, 'What a mod can call', 20, '#e8edf7', bold=True); T(822, 142, 'the $ engine interface', 14, '#9fb0cc', MONO)
rows = [
 ('$.model', 'ask the model yourself', '19'), ('$.agent', 'spawn and steer subagents', '20'),
 ('$.session', 'compact, load, append rows', '17 21 A1'),
 ('$.session  facts', 'cwd, root, id, model, turns, usage, version', ''),
 ('$.session  surfaces, identity', 'surfaces, authorize, identity, machine', ''),
 ('$.prompt', 'read, fill, paint, compose', '03 05 06'), ('$.tool', 'register and call tools', '01 02 08'),
 ('$.command', 'add /commands', '09'), ('$.ui', 'panes, toasts, status, copy, selection', '10 11 14'),
 ('$.theme  $.audio', 'colors, sound, speech', '24'), ('$.fs  $.process', 'files and programs', '23'),
 ('$.http  $.wasm', 'network, WebAssembly', '23'), ('$.mcp', 'MCP servers', '23'),
 ('$.state  $.store', 'memory, hot reload, disk', '18'), ('$.clock', 'timers', '04 18'),
 ('$.vcs', 'any version control', '25'), ('$.turn', 'abort or watch a turn', '22'),
 ('$.config  $.settings', 'settings rows, read settings', '09 23'),
 ('$.plugin  $.env', 'own name and folder, environment variables', ''),
 ('$.telemetry', 'log or mark a record to a destination', ''),
]
ry = 158
for t, d, n in rows:
    R_(816, ry, 348, 35, GREY, fill='#0b0f18', rx=6)
    T(826, ry + 15, t, 13, BLUE, MONO, bold=True); T(826, ry + 30, d, 12, '#e8edf7')
    if n: T(1154, ry + 22, n, 15, ORANGE, bold=True, anchor='end')
    ry += 41
assert ry - 41 + 35 + 10 <= SY + panel_h, (ry, SY + panel_h)
# ---- lifecycle
Y = SY + panel_h + 36
T(30, Y, 'Session life: from load to exit', 22, '#e8edf7', bold=True)
ax = [40, 270, 500, 730, 960]
box(480, Y + 20, 240, 70, 'Attach or detach', [('m', 'session.attach  session.detach'), ('s', 'a remote surface joins or leaves')], '', GREEN)
ry = Y + 120
arrow(600, Y + 90, 600, ry - 2, GREEN)
names = [('Engine create', ['engine.create'], 'add nouns to $ for other mods'), ('Plugin register', ['plugin.register'], 'allow or refuse a mod at load'),
         ('Session start', ['session.start'], 'once per loaded mod'), ('Turns', [], 'one turn, in order, below'), ('Session end', ['session.end'], 'exit, clear, resume, logout')]
for i, (t, m, d) in enumerate(names):
    box(ax[i], ry, 200, 86, t, [('m', x) for x in m] + [('s', d)], '', GREY if i != 3 else GREY, dash='6 5' if i == 3 else '')
for i in range(4): arrow(ax[i] + 200, ry + 43, ax[i + 1] - 2, ry + 43)
# ---- turn
Y2 = ry + 86 + 44
T(30, Y2, 'One turn, in order: every step is a hook a mod can watch, change or replace', 22, '#e8edf7', bold=True)
box(250, Y2 + 20, 200, 86, 'Turn from outside', [('m', '$.prompt.submit'), ('m', 'session.receive')], '04', GREEN)
r1 = Y2 + 140
arrow(270, Y2 + 106, 270, r1 - 2, GREEN)
steps1 = [('Prompt typed', ['prompt.edit'], '05'), ('Prompt sent', ['prompt.submit'], '03'), ('@-mentions', ['prompt.mention', 'prompt.attachment'], '07'),
          ('System prompt', ['prompt.compose', 'prompt.section'], '06'), ('Model request', ['turn.start', 'turn.step'], '22')]
for i, (t, m, n) in enumerate(steps1): box(ax[i], r1, 200, 86, t, [('m', x) for x in m], n)
for i in range(4): arrow(ax[i] + 200, r1 + 43, ax[i + 1] - 2, r1 + 43)
T(950, r1 + 112, 'Claude asks for a tool', 13, '#9fb0cc')
r2 = r1 + 150
o.append('<path d="M 940 %d L 940 %d L 125 %d L 125 %d" fill="none" stroke="%s" stroke-width="2.5" marker-end="url(#a)"/>' % (r1 + 86, r1 + 120, r1 + 120, r2 - 2, ORANGE))
x2 = [40, 230, 420, 610, 800, 990]
steps2 = [('Permission', ['tool.check'], '02'), ('Tool runs', ['tool.call', 'tool.register'], '01 08'), ('Subagents', ['agent.spawn', 'agent.report'], '20'),
          ('Rows stored', ['session.append'], '17'), ('Turn done', ['turn.complete'], '22'), ('Compaction', ['session.compact'], '21 A1')]
for i, (t, m, n) in enumerate(steps2): box(x2[i], r2, 170, 86, t, [('m', x) for x in m], n)
for i in range(5): arrow(x2[i] + 170, r2 + 43, x2[i + 1] - 2, r2 + 43)
cy = r2 + 86 + 20
box(40, cy, 1120, 64, 'Classic hook events: settings hooks, all hookable', [('m', 'classic.PreToolUse  classic.PostToolUse  classic.Stop  classic.SessionStart  ...  35 in all'),
    ('s', 'The hooks from settings files are events too. Each fires at the matching step above.')], '', GREY)
fy = cy + 64 + 30
T(40, fy, 'Tool results go back to the model, so the tool steps repeat until the turn is done.', 15, '#9fb0cc')
T(40, fy + 26, 'Where it shows: terminal, desktop, mobile and VS Code share most boxes. Terminal only: paint (05), process (23).', 14, '#9fb0cc')
T(40, fy + 48, 'Terminal and desktop only: 02, 09, 10, 11. Desktop and mobile only: 24. Mods are an early-access API.', 14, '#9fb0cc')
# ---- index
iy = fy + 80
R_(40, iy, 1120, 150, GREY)
T(50, iy + 22, 'Index: all %d screen spots and %d building blocks, by name' % (len(spots), len(els)), 15, '#e8edf7', bold=True)
for i in range(0, len(spots), 10):
    T(50, iy + 44 + 18 * (i // 10), '  '.join(spots[i:i + 10]), 12, '#9fb0cc', MONO, extra=' data-index="spots"')
T(50, iy + 112, 'Building blocks: what a drawing is made of', 13, '#e8edf7', bold=True)
T(50, iy + 132, '  '.join(els), 12, '#9fb0cc', MONO, extra=' data-index="elements"')
H = iy + 150 + 24
head = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" role="img" aria-label="Map of everything a Claude Code mod can do">\n'
        '<title>What a Claude Code mod can do</title><defs><marker id="a" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#ffb454"/></marker></defs>\n'
        '<rect x="0" y="0" width="%d" height="%d" fill="#0f1420"/>\n') % (W, H, W, H, W, H)
open(R + '/docs/capability-map.svg', 'w').write(head + '\n'.join(o) + '\n</svg>\n')
# ---- labels
p = R + '/docs/capabilities.json'
c = json.load(open(p))
EV = {'telemetry.log': '$.telemetry', 'telemetry.mark': '$.telemetry', 'session.start': 'Session start', 'session.end': 'Session end',
      'session.attach': 'Attach or detach', 'session.detach': 'Attach or detach', 'engine.create': 'Engine create', 'plugin.register': 'Plugin register',
      'ui.message': 'Pixels and layers', 'ui.fault': 'Pixels and layers', 'ui.pointer': 'Backdrop behind it all'}
for k, v in EV.items(): c['events'][k]['map'] = v
c['classic_map'] = 'Classic hook events: settings hooks, all hookable'
for k in ('plugin', 'env'): c['nouns'][k]['map'] = '$.plugin  $.env'
c['nouns']['telemetry']['map'] = '$.telemetry'
for m, e in c['methods'].items():
    if e.get('map') in ('Facts about the session',): e['map'] = '$.session  facts'
    if e.get('map') == 'Remote surfaces and identity': e['map'] = '$.session  surfaces, identity'
    if e.get('map') == 'Clipboard and selection': e['map'] = '$.ui'
    if e.get('map') == 'Count and log': e['map'] = '$.telemetry'
    if e.get('map') == 'Under it all': e['map'] = 'Pixels and layers'
    if e.get('map') == 'Colors, sound': e['map'] = 'Backdrop behind it all'
SP = {'InfoNotice': 'Info line under the logo', 'ToolGroup': 'Folded tool runs', 'ToolProgress': 'Live tool progress', 'AgentRow': 'Agent list row',
      'CommandOutput': 'Command output', 'Placed': 'Rows of your own, kept on resume', 'SessionMode': 'Mode labels', 'ContextMenu': 'Right-click menu',
      'Backdrop': 'Backdrop behind it all', 'Underlay': 'Pixels and layers', 'UnderlayList': 'Pixels and layers',
      'CommandRow': 'Slash commands and /config rows', 'BesidePromptList': 'Cell beside it', 'PromptHint': 'Hint and tips', 'Placeholder': 'Hint and tips'}
for k, v in SP.items(): c['spots'][k]['map'] = v
for k, e in c['events'].items():
    if e['map'] in ('Under it all', 'Colors, sound'): e['map'] = {'Under it all': 'Pixels and layers', 'Colors, sound': 'Backdrop behind it all'}[e['map']]
for k, e in c['spots'].items():
    if e['map'] in ('Colors, sound',): e['map'] = 'Backdrop behind it all'
json.dump(c, open(p, 'w'), indent=1, ensure_ascii=False)
print(H)
