"""Draws docs/capability-map.svg: one picture of everything a Claude Code mod can do.

Run: python3 tools/gen_map.py   (then python3 tools/coverage.py)

Every count, demo number and gallery marker is read at run time: items from the type file
(tools/coverage.py), demo numbers from docs/capabilities.json plus the demo folders whose code
uses the item, markers from docs/gallery/<Name>/after.svg. A new demo folder shows up on the next run.
It also writes the map label of every item into docs/capabilities.json, so coverage.py can check
that each one is on the picture.
"""
import html, json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, R + "/tools")
import coverage as C

LS = C.read(C.find_type_file())
FOUND = C.extract(LS)
VER = C.version(LS)
CAPS = json.load(open(R + "/docs/capabilities.json"))

SANS = 'system-ui,-apple-system,Segoe UI,Helvetica,Arial,sans-serif'
MONO = 'ui-monospace,SFMono-Regular,Menlo,Consolas,monospace'
BG, TX, DIM, FAINT = '#0f1420', '#e8edf7', '#a9b8d2', '#6f7f9c'
SCREEN, HOOK, DOLLAR, BLOCK = '#d9a0ff', '#4fd6be', '#5ec8ff', '#9be37f'
NUM, A1C = '#ffb454', '#ff7eb6'
W = 1200
o = []


# ---------- data
def demos(group, name):
    """Demo numbers for one item: the ones declared in capabilities.json plus every demo whose code uses it
    (tools/coverage.py examples). Only finished demo folders count: a number never shows without its folder."""
    key = {'methods': '$.' + name, 'nouns': '$.' + name, 'classic': 'classic.' + name}.get(group, name)
    declared = tuple(CAPS.get(group, {}).get(name, {}).get('demos', []))
    out = C.examples(key, declared)
    built = {m.group(1) for x in out for m in [re.match(r'\[(\w+)\]\(', x)] if m} & DONE
    return sorted(built, key=lambda d: (d not in declared, d)), []


def merge(*pairs):
    b = []
    for p in pairs:
        b += [x for x in p[0] if x not in b]
    return b, []


def gallery(name):
    return os.path.isfile(os.path.join(R, 'docs', 'gallery', name, 'after.svg'))


# A demo counts once its folder has a README and a recording (one still being built does not).
DONE = {f[:2] for f in C.demo_folders() if all(os.path.isfile(os.path.join(R, f, x)) for x in ('README.md', 'recording.svg'))}
MAXN = 4  # numbers shown per box; the rest as +N (all are in docs/ALL_INTERFACES.md)

# A1 (claude-selfcompact, its own repository) uses these items.
A1 = {'session.compact', 'turn.step', 'BesidePrompt', 'noun:session', 'noun:tool'}


# ---------- drawing helpers
def esc(t):
    return html.escape(t, quote=False)


def T(x, y, t, size=13, fill=TX, font=SANS, bold=False, anchor='start', extra=''):
    o.append('<text x="%s" y="%s" font-family="%s" font-size="%s" fill="%s"%s text-anchor="%s"%s>%s</text>' % (
        x, y, font, size, fill, ' font-weight="700"' if bold else '', anchor, extra, esc(t)))


def RECT(x, y, w, h, stroke, fill='none', op=0.0, rx=8, sw=1.5, dash=''):
    o.append('<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="%s"%s stroke="%s" stroke-width="%s"%s/>' % (
        x, y, w, h, rx, fill, ' fill-opacity="%s"' % op if op else '', stroke, sw, ' stroke-dasharray="%s"' % dash if dash else ''))


def tw(t, size, mono=False, bold=False):
    """Rough text width in px (used to wrap and to check that nothing runs out of its box)."""
    return len(t) * size * (0.61 if mono else (0.6 if bold else 0.54))


def clip(t, width, size):
    """Cut a plain line at a word so it fits width (rough estimate); adds ... when cut."""
    if tw(t, size) <= width:
        return t
    ws = t.split()
    while ws and tw(' '.join(ws) + '...', size) > width:
        ws.pop()
    return ' '.join(ws) + '...'


def wrap(words, width, size, mono=False, sep=' '):
    lines, cur = [], ''
    for w_ in words:
        nxt = (cur + sep + w_) if cur else w_
        if cur and tw(nxt, size, mono) > width:
            lines.append(cur); cur = w_
        else:
            cur = nxt
    return lines + ([cur] if cur else [])


def camera(x, y, color=TX):
    """Small camera icon, top-left at (x, y), 14 x 10: the item has a gallery picture."""
    o.append('<g fill="none" stroke="%s" stroke-width="1.4"><rect x="%s" y="%s" width="14" height="10" rx="2"/>'
             '<circle cx="%s" cy="%s" r="2.6"/><path d="M%s %s h4"/></g>' % (color, x, y + 1, x + 7, y + 6, x + 3, y - 0.5))


def tags(xr, y, nums, a1=False, cam=False, minx=0):
    """Right-aligned demo numbers (orange), A1 (pink) and a camera; as many numbers as fit right of minx,
    the rest as +N. Returns the left x of what it drew."""
    built = nums[0]
    fixed = (tw('A1', 12, bold=True) + 5 if a1 else 0) + (20 if cam else 0)
    for k in range(min(len(built), MAXN), -1, -1):
        more = len(built) - k
        parts = [(t, True) for t in built[:k]] + ([('+%d' % more, False)] if more else [])
        if k == 0 or xr - fixed - sum(tw(t, 12, bold=True) + 5 for t, _ in parts) >= minx:
            break
    if a1: parts.append(('A1', True))
    x = xr
    for t, b in reversed(parts):
        T(x, y, t, 12, A1C if t == 'A1' else NUM, bold=True, anchor='end', extra='' if b else ' opacity="0.8"'); x -= tw(t, 12, bold=True) + 5
    if cam:
        camera(x - 15, y - 10); x -= 20
    return x


WARN = []


def fit(label, x, w, t, size, mono=False, bold=False):
    if x + tw(t, size, mono, bold) > w + 1:
        WARN.append('%s: %r may not fit' % (label, t))


def box(x, y, w, h, color, title, code='', nums=([], []), a1=False, cam=False, dash='', index=None, op=0.10):
    RECT(x, y, w, h, color, color, op, dash=dash)
    left = tags(x + w - 8, y + 17, nums, a1, cam, x + 9 + tw(title, 13, bold=True) + 6)
    T(x + 9, y + 17, title, 13, TX, bold=True); fit(title, x + 9, left - 4, title, 13, bold=True)
    if code:
        T(x + 9, y + 33, code, 11, DIM, MONO, extra=' data-index="%s"' % index if index else '')
        fit(title, x + 9, x + w - 6, code, 11, mono=True)


def icon(kind, cx, cy, color):
    o.append('<circle cx="%s" cy="%s" r="17" fill="%s" fill-opacity="0.18" stroke="%s" stroke-width="1.5"/>' % (cx, cy, color, color))
    g = '<g fill="none" stroke="%s" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">' % color
    if kind == 'screen':
        o.append(g + '<rect x="%s" y="%s" width="18" height="12" rx="2"/><path d="M%s %s v3 M%s %s h10"/></g>' % (cx - 9, cy - 9, cx, cy + 3, cx - 5, cy + 7))
    elif kind == 'hook':
        o.append(g + '<path d="M%s %s v11 a5 5 0 0 1 -10 0 v-3 l3 3"/><circle cx="%s" cy="%s" r="2"/></g>' % (cx + 4, cy - 7, cx + 4, cy - 10))
    elif kind == 'dollar':
        T(cx, cy + 6, '$', 18, color, MONO, True, 'middle')
    elif kind == 'blocks':
        o.append(g + ''.join('<rect x="%s" y="%s" width="7" height="7" rx="1"/>' % (cx - 8 + dx, cy - 8 + dy) for dx, dy in ((0, 0), (9, 0), (0, 9), (9, 9))) + '</g>')


def band(y, kind, color, title, sentence):
    icon(kind, 48, y - 7, color)
    T(76, y, title, 22, TX, bold=True)
    T(76, y + 24, sentence, 15, DIM)
    o.append('<line x1="24" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="2" stroke-opacity="0.6"/>' % (y - 34, W - 24, y - 34, color))
    return y + 44


def arrow(x1, y1, x2, y2, c=FAINT):
    o.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="2" marker-end="url(#a)"/>' % (x1, y1, x2, y2, c))


LABEL = {}  # item -> text on the map that coverage.py looks for


# ---------- header
T(30, 46, 'What a Claude Code mod can do', 30, TX, bold=True)
n = {k: len(FOUND[k]) for k in FOUND}
built_folders = sorted(DONE)
T(30, 74, 'Claude Code %s: %d hook events (and the %d classic settings hooks), %d nouns on $ with %d methods, %d screen spots, %d building blocks.'
  % (VER, n['events'], n['classic'], n['nouns'], n['methods'], n['spots'], n['elements']), 15, DIM)
T(30, 94, 'Every one has its own box below. A mod can do all of it; %d numbered demos in this repository show it working.' % len(built_folders), 15, DIM)
ly = 112
RECT(24, ly, W - 48, 74, FAINT, '#ffffff', 0.04, rx=10, sw=1)
T(40, ly + 22, 'How to read it', 13, TX, bold=True)
leg = [
    (lambda x, y: T(x, y, '01 12', 12, NUM, bold=True), 'demo folders that use it, the one made for it first (none = no demo yet)'),
    (lambda x, y: T(x, y, '+3', 12, NUM, bold=True, extra=' opacity="0.8"'), 'and 3 more demos (all listed in docs/ALL_INTERFACES.md)'),
    (lambda x, y: T(x, y, 'A1', 12, A1C, bold=True), 'used by A1, claude-selfcompact (own repository)'),
    (lambda x, y: camera(x + 4, y - 10), 'has a before/after picture in docs/gallery'),
]
for i, (draw, text) in enumerate(leg):
    x, y = 160 + (i % 2) * 570, ly + 22 + (i // 2) * 24
    draw(x, y); T(x + 44, y, text, 13, DIM)
cx = 40
for c, t in ((SCREEN, 'screen'), (HOOK, 'hooks'), (DOLLAR, 'calls on $'), (BLOCK, 'building blocks')):
    RECT(cx, ly + 54, 12, 12, c, c, 0.35, rx=3, sw=1); T(cx + 18, ly + 65, t, 12, DIM); cx += 30 + tw(t, 12)
T(cx + 10, ly + 65, 'Grey box text in code font = the name a mod writes. Dashed box = drawn by a $.ui call, not a screen spot.', 12, FAINT)

# ---------- band 1: the screen
y = band(ly + 74 + 70, 'screen', SCREEN, '1  Draw on the screen',
         'A ui.render hook can replace, wrap or add to each of these %d spots. They sit where they appear in a real session.' % n['spots'])
SPOT_TITLE = {
    'Welcome': 'Logo block at the top', 'InfoNotice': 'Info line under the logo', 'UserMessage': 'Your message',
    'AssistantMessage': "Claude's reply", 'CodeBlock': 'Code block in a reply', 'Placed': 'Rows of your own, kept on resume',
    'ToolUse': 'Tool call row', 'ToolResult': 'Tool result under it', 'ToolGroup': 'Folded run of tool calls',
    'ToolProgress': 'Live progress of a running tool', 'CommandOutput': 'What a slash command printed', 'Spinner': 'Spinner line while Claude works',
    'TurnDuration': 'Line that closes a turn', 'CommandRow': 'Row in the slash menu', 'AbovePrompt': 'Band above the prompt',
    'AbovePromptList': "Order of the band's rows", 'Placeholder': 'Example text in an empty prompt', 'Ask': 'Permission dialog',
    'AskUserQuestion': "Claude's question dialog", 'StatusLine': 'Status line', 'PromptHint': 'Hint in the footer',
    'SessionMode': 'Mode labels in the footer', 'BesidePrompt': 'Cell at the right end', 'BesidePromptList': 'Order of the cells',
    'AgentRow': 'Row in the agent list', 'Pane': 'Docked pane beside the chat', 'Underlay': 'Layer under the screen',
    'UnderlayList': 'Order of the layers', 'Backdrop': 'Moving picture behind the chat', 'ContextMenu': 'Right-click menu',
}
placed_spots = set()


def spot(x, y, w, name, h=42):
    t = SPOT_TITLE.get(name, CAPS['spots'].get(name, {}).get('line', name))
    LABEL[('spots', name)] = t; placed_spots.add(name)
    box(x, y, w, h, SCREEN, t, name, demos('spots', name), name in A1, gallery(name), index='spots')


def extra(x, y, w, title, code, items, h=42):
    """A dashed box for something a $.ui call puts on the screen (not a spot)."""
    nums = merge(*[demos('methods', i) for i in items])
    box(x, y, w, h, DOLLAR, title, code, nums, False, any(gallery(i) for i in items), dash='5 4', op=0.06)


SX, SW = 40, W - 80
top = y
RECT(SX, top, SW, 0, '#3b4a66', '#0b0f18', 0, rx=12, sw=2); frame = len(o) - 1
T(SX + 14, top + 20, 'A Claude Code session, top to bottom (terminal shown; desktop, mobile and VS Code draw the same spots)', 12, FAINT)
MX, MW = SX + 14, 720          # main column
PX, PW = MX + MW + 14, SX + SW - 14 - (MX + MW + 14)   # pane column
half = (MW - 10) // 2
yy = top + 32
spot(MX, yy, half, 'Welcome'); extra(MX + half + 10, yy, half, 'Pop-up note, top right', '$.ui.toast  $.ui.notify', ['ui.toast', 'ui.notify', 'ui.cancelNotify']); yy += 50
spot(MX, yy, half, 'InfoNotice'); yy += 50
T(MX, yy + 12, 'Transcript: the conversation, row by row', 12, FAINT); yy += 20
pane_top = yy
for a, b in (('UserMessage', 'AssistantMessage'), ('CodeBlock', 'Placed'), ('ToolUse', 'ToolResult'), ('ToolGroup', 'ToolProgress')):
    spot(MX, yy, half, a); spot(MX + half + 10, yy, half, b); yy += 50
spot(MX, yy, half, 'CommandOutput'); extra(MX + half + 10, yy, half, 'Dim note rows', '$.ui.log', ['ui.log']); yy += 50
spot(MX, yy, half, 'Spinner'); spot(MX + half + 10, yy, half, 'TurnDuration'); yy += 50
spot(MX, yy, half, 'CommandRow'); T(MX + half + 18, yy + 26, 'shows over the prompt while you type /', 12, FAINT); yy += 50
spot(MX, yy, half, 'AbovePrompt'); spot(MX + half + 10, yy, half, 'AbovePromptList'); yy += 50
pane_bottom = yy - 8
# docked pane, drawn like the real one
RECT(PX, pane_top, PW, pane_bottom - pane_top, SCREEN, SCREEN, 0.10)
LABEL[('spots', 'Pane')] = SPOT_TITLE['Pane']; placed_spots.add('Pane')
left = tags(PX + PW - 8, pane_top + 33, demos('spots', 'Pane'), False, gallery('Pane'), PX + 50)
T(PX + 9, pane_top + 17, SPOT_TITLE['Pane'], 13, TX, bold=True)
T(PX + 9, pane_top + 33, 'Pane', 11, DIM, MONO, extra=' data-index="spots"')
for i, lab in enumerate(['[ Keep ]  [ Revert ]', '[ type here______ ]', '( pick one      v )']):
    RECT(PX + 14, pane_top + 50 + 40 * i, PW - 28, 30, '#3b4a66', '#0b0f18', 0, rx=6, sw=1); T(PX + 26, pane_top + 70 + 40 * i, lab, 12, DIM, MONO)
for i, l in enumerate(['Your own tree of building blocks.', 'It takes keys, focus, scrolling', 'and presses (ui.key, ui.focus,', 'ui.scroll, ui.press: demo 10).',
                       'Open and close it with', '$.ui.open  $.ui.close  $.ui.panes']):
    T(PX + 14, pane_top + 186 + 18 * i, l, 12, DIM, MONO if i == 5 else SANS)
extra(PX + 8, pane_bottom - 52, PW - 16, 'Its own code on the screen', 'Client block  $.ui.blit', ['ui.blit'])
# prompt box
RECT(MX, yy, SX + SW - 14 - MX, 62, SCREEN, SCREEN, 0.05, sw=2)
T(MX + 10, yy + 18, 'The prompt box', 13, TX, bold=True)
T(MX + 10, yy + 36, 'Paint the draft, add typeahead rows, fill it, suggest the next prompt:', 12, DIM)
T(MX + 10, yy + 52, 'prompt.edit  prompt.autocomplete  $.prompt.paint  $.prompt.suggest  (demo 05)', 11, DIM, MONO)
spot(MX + 520, yy + 10, 380, 'Placeholder'); yy += 70
full = SX + SW - 14 - MX
q = (full - 10) // 2
T(MX, yy + 12, "When Claude asks, a dialog takes the prompt's place:", 12, FAINT); yy += 20
spot(MX, yy, q, 'Ask'); spot(MX + q + 10, yy, q, 'AskUserQuestion'); yy += 50
spot(MX, yy, q, 'StatusLine'); extra(MX + q + 10, yy, q, 'A line pinned under the prompt', '$.ui.status', ['ui.status']); yy += 50
qq = (full - 30) // 4
for i, s in enumerate(['PromptHint', 'SessionMode', 'BesidePrompt', 'BesidePromptList']):
    spot(MX + i * (qq + 10), yy, qq, s)
yy += 50
spot(MX, yy, q, 'AgentRow'); T(MX + q + 18, yy + 26, 'the list of running subagents, under the footer', 12, FAINT); yy += 50
o[frame] = o[frame].replace('height="0"', 'height="%d"' % (yy - top))
yy += 14
T(SX, yy + 12, 'Behind and around the screen', 12, FAINT); yy += 20
qa = (SW - 30) // 4
for i, s in enumerate(['Underlay', 'UnderlayList', 'Backdrop', 'ContextMenu']):
    spot(SX + i * (qa + 10), yy, qa, s)
yy += 50
for s in FOUND['spots']:
    if s not in placed_spots:  # a new spot from a newer Claude Code: shown here until it gets its place
        spot(SX, yy, 360, s); yy += 50
T(SX, yy + 14, 'Where it shows: Underlay and pixels in the terminal; Backdrop, right-click menu, theme and sound on desktop and mobile.', 13, DIM)
T(SX, yy + 32, 'Terminal and desktop only: permission verdicts (02), commands (09), panes (10), band and cell (11). Paint (05) and programs (23): terminal only.', 13, DIM)
yy += 44

# ---------- band 2: hooks
y = band(yy + 70, 'hook', HOOK, '2  Hear and change what Claude Code does',
         'Each of these %d moments calls the mod first. The mod can watch it, change it, or answer in its place.' % n['events'])
GLOSS = {
    'engine.create': 'add nouns to $ for others', 'plugin.register': 'allow or refuse a mod', 'session.start': 'a session began',
    'session.attach': 'a remote client joined', 'session.detach': 'a remote client left', 'session.end': 'exit, clear, resume, logout',
    'session.receive': 'a message came in', 'session.send': 'a message goes out', 'prompt.edit': 'what the box shows',
    'prompt.change': 'the text changed', 'prompt.fill': 'a draft is put in', 'prompt.suggest': 'a dim next prompt',
    'prompt.autocomplete': 'add typeahead rows', 'prompt.submit': 'hold, rewrite or drop', 'prompt.mention': 'what @path reads',
    'prompt.attachment': 'reminders for the model', 'prompt.compose': 'all system prompt parts', 'prompt.section': 'one named part',
    'prompt.context': 'first-message context', 'skill.prompt': "a skill's text", 'attribution.text': 'commit and PR trailer text',
    'turn.start': 'a model turn begins', 'turn.step': 'each request to the model', 'tool.offer': 'hide or show a tool',
    'tool.describe': "a tool's description", 'agent.offer': 'hide an agent type', 'tool.check': 'allow, ask or deny',
    'tool.judge': "auto mode's classifier", 'tool.call': 'before a tool runs', 'tool.run': 'the real result',
    'agent.spawn': 'an agent starts', 'agent.report': 'its report comes back', 'session.append': 'a row is saved',
    'turn.complete': "the turn's final text", 'session.stop': 'the person pressed Stop', 'session.compact': 'what a compaction keeps',
    'session.load': 'resume, clear, branch, rewind', 'session.measure': 'tokens, cost, limits', 'session.state': 'busy, waiting, idle',
    'ui.render': 'draw any screen spot', 'ui.resolve': 'pick the building blocks', 'ui.press': 'a button was pressed',
    'ui.input': 'an input changed', 'ui.select': 'a choice was picked', 'ui.key': 'a key was pressed', 'ui.scroll': 'allow or stop a scroll',
    'ui.focus': 'allow or stop a focus move', 'ui.pointer': 'a click on the backdrop', 'ui.message': 'a Client block wrote back',
    'ui.fault': 'a Client block failed', 'ui.tip': 'the tip under the spinner', 'ui.offer': 'turn down upsell hints',
    'command.run': 'a /command runs', 'command.describe': "a command's menu text", 'config.set': 'a /config row changes',
    'config.describe': 'relabel or hide a row', 'vcs.detect': 'which system a folder uses', 'vcs.diff': 'what changed',
    'vcs.isolate': 'a copy for an agent', 'vcs.list': 'list working copies', 'vcs.status': 'what removing would lose',
    'vcs.release': 'may a copy go?', 'telemetry.log': 'a log record', 'telemetry.mark': 'a feature-use mark',
}
GROUPS = [
    ('Session life, once per session', True, [
        ('Engine starts', ['engine.create']), ('A mod loads', ['plugin.register']), ('Session starts', ['session.start']),
        ('Remote clients', ['session.attach', 'session.detach']), ('Session ends', ['session.end'])]),
    ('One turn, in order (the tool steps repeat until Claude is done)', True, [
        ('Turn from outside', ['session.receive', 'session.send']),
        ('Typing in the prompt', ['prompt.edit', 'prompt.change', 'prompt.fill', 'prompt.suggest', 'prompt.autocomplete']),
        ('Prompt sent', ['prompt.submit']), ('@-mentions, reminders', ['prompt.mention', 'prompt.attachment']),
        ('System prompt', ['prompt.compose', 'prompt.section', 'prompt.context', 'skill.prompt', 'attribution.text'])]),
    (None, True, [
        ('Model request', ['turn.start', 'turn.step']), ('Tools offered', ['tool.offer', 'tool.describe', 'agent.offer']),
        ('Permission', ['tool.check', 'tool.judge']), ('Tool runs', ['tool.call', 'tool.run']), ('Subagents', ['agent.spawn', 'agent.report'])]),
    (None, True, [
        ('Row stored', ['session.append']), ('Turn done', ['turn.complete', 'session.stop']),
        ('Compaction, swaps', ['session.compact', 'session.load']), ('Status numbers', ['session.measure', 'session.state'])]),
    ('Any time', False, [
        ('Screen and input', ['ui.render', 'ui.resolve', 'ui.press', 'ui.input', 'ui.select', 'ui.key', 'ui.scroll', 'ui.focus',
                              'ui.pointer', 'ui.message', 'ui.fault', 'ui.tip', 'ui.offer']),
        ('Commands, /config', ['command.run', 'command.describe', 'config.set', 'config.describe']),
        ('Version control', ['vcs.detect', 'vcs.diff', 'vcs.isolate', 'vcs.list', 'vcs.status', 'vcs.release']),
        ('Logs and marks', ['telemetry.log', 'telemetry.mark'])]),
]
grouped = {e for _, _, gs in GROUPS for _, es in gs for e in es}
new = [e for e in FOUND['events'] if e not in grouped]
if new:
    GROUPS.append(('New in this Claude Code, not grouped yet', False, [('New events', new)]))
CH = 34
yy = y
for caption, flow, gs in GROUPS:
    if caption:
        T(40, yy + 14, caption, 14, TX, bold=True); yy += 24
    cols = [2 if len(es) > 8 else 1 for _, es in gs]
    unit = (W - 80 - 14 * (len(gs) - 1)) / sum(c + (0 if c == 1 else 0.6) for c in cols)
    ws = [int(unit * (c + (0 if c == 1 else 0.6))) for c in cols]
    hs = [30 + -(-len(es) // c) * (CH + 4) + 4 for (_, es), c in zip(gs, cols)]
    h = max(hs)
    x = 40
    for i, ((title, es), c, w) in enumerate(zip(gs, cols, ws)):
        nums = merge(*[demos('events', e) for e in es])
        RECT(x, yy, w, h, HOOK, HOOK, 0.08)
        T(x + 9, yy + 19, title, 13, TX, bold=True); fit(title, x + 9, x + w, title, 13, bold=True)
        cw = (w - 16 - 6 * (c - 1)) / c
        for j, e in enumerate(es):
            cx_, cy_ = x + 8 + (j // -(-len(es) // c)) * (cw + 6), yy + 28 + (j % -(-len(es) // c)) * (CH + 4)
            RECT(cx_, cy_, cw, CH, HOOK, '#0b0f18', 0, rx=5, sw=1)
            left = tags(cx_ + cw - 6, cy_ + 14, demos('events', e), e in A1, gallery(e), cx_ + 7 + tw(e, 12, True, True) + 4)
            T(cx_ + 7, cy_ + 14, e, 12, HOOK, MONO, True, extra=' data-index="events"'); fit(e, cx_ + 7, left - 2, e, 12, True)
            g = clip(GLOSS.get(e) or CAPS['events'].get(e, {}).get('line', ''), cw - 12, 11)
            T(cx_ + 7, cy_ + 29, g, 11, DIM); fit(e, cx_ + 7, cx_ + cw, g, 11)
            LABEL[('events', e)] = e
        if flow and i < len(gs) - 1:
            arrow(x + w + 1, yy + h / 2, x + w + 12, yy + h / 2)
        x += w + 14
    yy += h + 14
# classic hooks: each its own small box
cl = FOUND['classic']
CLASSIC_GLOSS = {'UserPromptExpansion': 'A /command or skill is expanded', 'Elicitation': 'An MCP server asks the person',
                 'ElicitationResult': 'The person answered MCP', 'DirectoryAdded': 'A folder joined the session'}
title = 'Classic settings hooks: the %d hook events from settings files, also open to a mod' % len(cl)
T(40, yy + 14, title, 14, TX, bold=True)
CAPS['classic_map'] = title
T(40, yy + 32, 'Each fires at the matching step above. A mod hooks them as classic.<Name>, for example classic.PreToolUse.', 12, DIM)
yy += 42
per = 5
cw = (W - 80 - 8 * (per - 1)) / per
for i, e in enumerate(cl):
    cx_, cy_ = 40 + (i % per) * (cw + 8), yy + (i // per) * 40
    RECT(cx_, cy_, cw, 34, HOOK, HOOK, 0.06, rx=5, sw=1)
    T(cx_ + 8, cy_ + 29, clip(CLASSIC_GLOSS.get(e) or CAPS['classic'].get(e, {}).get('line', '').rstrip('.'), cw - 14, 11), 11, DIM)
    left = tags(cx_ + cw - 6, cy_ + 16, demos('classic', e), False, gallery('classic.' + e), cx_ + 8 + tw(e, 12, True) + 4)
    T(cx_ + 8, cy_ + 16, e, 12, TX, MONO, extra=' data-index="classic"'); fit(e, cx_ + 8, left, e, 12, True)
yy += -(-len(cl) // per) * 40 + 4

# ---------- band 3: $
y = band(yy + 70, 'dollar', DOLLAR, '3  Call Claude Code back through $',
         'Any hook gets $. Its %d nouns hold %d methods: ask the model, run tools and programs, keep memory, and more.' % (n['nouns'], n['methods']))
NOUN_TITLE = {
    'prompt': 'Read and write the prompt', 'model': 'Ask the model yourself', 'agent': 'Run subagents', 'tool': 'Tools for the model',
    'session': 'The session and its conversation', 'turn': 'Stop a running turn', 'command': 'Slash commands', 'config': '/config rows',
    'ui': 'Screen: panes, toasts, rows', 'theme': 'Colour theme', 'audio': 'Sound and speech', 'settings': "Read the person's settings",
    'state': 'Memory through a reload', 'store': 'Memory across sessions', 'clock': 'Time and timers', 'env': 'Environment variables',
    'fs': 'Files', 'process': 'Run programs', 'http': 'Network', 'wasm': 'WebAssembly',
    'mcp': 'MCP servers', 'vcs': 'Any version control', 'plugin': "The mod's own name and folder", 'telemetry': 'Logs and usage marks',
}
order = [k for k in NOUN_TITLE if k in FOUND['nouns']] + [k for k in FOUND['nouns'] if k not in NOUN_TITLE]
meth = {}
for m in FOUND['methods']:
    meth.setdefault(m.split('.')[0], []).append(m.split('.', 1)[1])
per = 4
bw = (W - 80 - 12 * (per - 1)) / per
yy = y
for r in range(0, len(order), per):
    row = order[r:r + per]
    lines = {k: wrap(meth.get(k, []), bw - 18, 11, True, '  ') for k in row}
    h = 42 + 15 * max(len(v) for v in lines.values()) + 6
    for i, k in enumerate(row):
        x = 40 + i * (bw + 12)
        t = NOUN_TITLE.get(k) or CAPS['nouns'].get(k, {}).get('line', k)
        nums = merge(demos('nouns', k), *[demos('methods', k + '.' + m) for m in meth.get(k, [])])
        cam = any(gallery(k + '.' + m) for m in meth.get(k, []))
        box(x, yy, bw, h, DOLLAR, t)
        tags(x + bw - 8, yy + 34, nums, 'noun:' + k in A1, cam, x + 9 + tw('$.' + k, 12, True) + 8)
        T(x + 9, yy + 34, '$.' + k, 12, DOLLAR, MONO, True, extra=' data-index="nouns"')
        for j, l in enumerate(lines[k]):
            T(x + 9, yy + 50 + 15 * j, l, 11, TX, MONO, extra=' data-noun="%s"' % k)
        assert ' '.join(lines[k]).split() == meth.get(k, []), k
        LABEL[('nouns', k)] = t
        for m in meth.get(k, []):
            LABEL[('methods', k + '.' + m)] = t
    yy += h + 12

# ---------- band 4: building blocks
y = band(yy + 70, 'blocks', BLOCK, '4  Build what you draw',
         'A ui.render hook returns a tree of these %d blocks, taken from $.ui.resolve(e). Each surface draws them its own way.' % n['elements'])
per = 7
bw = (W - 80 - 10 * (per - 1)) / per
yy = y
els = FOUND['elements']
for r in range(0, len(els), per):
    row = els[r:r + per]
    ls = {k: wrap(CAPS['elements'].get(k, {}).get('line', '').split(), bw - 16, 11) for k in row}
    h = 26 + 14 * max(len(v) for v in ls.values()) + 24
    for i, k in enumerate(row):
        x = 40 + i * (bw + 10)
        RECT(x, yy, bw, h, BLOCK, BLOCK, 0.10)
        left = x + bw
        tags(x + bw - 7, yy + h - 9, demos('elements', k), False, gallery(k), x + 9)
        T(x + 9, yy + 18, k, 13, TX, MONO, True, extra=' data-index="elements"'); fit(k, x + 9, left, k, 13, True, True)
        for j, l in enumerate(ls[k]):
            T(x + 9, yy + 36 + 14 * j, l, 11, DIM)
    yy += h + 10
T(40, yy + 16, 'Svg and Shader draw on desktop and mobile; Raster and Image in the terminal. A Client block runs its own code and timers on the surface.', 13, DIM)
yy += 40

H = yy
head = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" role="img" '
        'aria-label="Map of everything a Claude Code mod can do: screen spots, hook events, calls on $ and building blocks">\n'
        '<title>What a Claude Code mod can do</title><defs><marker id="a" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">'
        '<path d="M0,0 L8,4 L0,8 z" fill="%s"/></marker></defs>\n<rect x="0" y="0" width="%d" height="%d" rx="14" fill="%s"/>\n') % (W, H, W, H, FAINT, W, H, BG)
open(R + '/docs/capability-map.svg', 'w').write(head + '\n'.join(o) + '\n</svg>\n')

# ---------- labels for coverage.py
for (g, k), t in LABEL.items():
    CAPS[g].setdefault(k, {})['map'] = t
for g in ('events', 'spots', 'nouns', 'methods'):
    for k in FOUND[g]:
        assert (g, k) in LABEL, (g, k)
json.dump(CAPS, open(R + '/docs/capabilities.json', 'w'), indent=1, ensure_ascii=False)
for w_ in WARN:
    print('fit warning:', w_)
print('height', H)
