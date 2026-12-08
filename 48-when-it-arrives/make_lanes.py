#!/usr/bin/env python3
"""Usage: python3 -I make_lanes.py -> reads results.json, writes timeline.svg and timeline.png.
One lane per agent. The boxes are the agent's requests to the model, left to right. Each way of giving it text is one row:
a dot where the mod fired it, an arrow to the request that first read it, a red X when it never arrives."""
import glob, html, json, os, subprocess
D = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(D, 'results.json')))
L = R['_labels']
G, Y, B, RD, GR = '#2e9e44', '#d69a00', '#1d7fd1', '#d03030', '#777'
CW, BH, RH = 88, 34, 50   # column width, box height, row height
X0 = 450                  # where the grid starts
out = []
OBX = 1500                # where the obeyed column starts (same x in both lanes)

def mode(xs):
    xs = [x for x in xs if x is not None]
    return max(set(xs), key=xs.count) if xs else None

def esc(t): return html.escape(str(t))
def text(x, y, t, size=14, fill='#111', weight='normal', anchor='start', family='DejaVu Sans, sans-serif'):
    out.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" text-anchor="{anchor}" font-family="{family}">{esc(t)}</text>')

def solo_txt(name):
    s = R[name].get('solo', [])
    if not s: return '-' if name in ('send', 'sendIdle', 'hSubmit') else 'not measured'
    return f"obeyed {sum(1 for x in s if x['obeyed'])} of {len(s)}"

def lane(title, y0, cols, rows, color):
    """cols: list of (key, label) where key is a request number or a gap marker. rows: (name, effect, function, kind, fire_key, read_key)."""
    x = {}
    cx = X0
    for key, label in cols:
        if isinstance(key, int):
            x[key] = cx
            out.append(f'<rect x="{cx}" y="{y0 + 40}" width="{CW - 8}" height="{BH}" rx="5" fill="{color}" stroke="#555"/>')
            text(cx + (CW - 8) / 2, y0 + 55, f'request {key}', 11, '#111', 'bold', 'middle')
            text(cx + (CW - 8) / 2, y0 + 69, label, 11, '#333', 'normal', 'middle')
            cx += CW
        else:
            x[key] = cx + 28
            out.append(f'<rect x="{cx}" y="{y0 + 36}" width="56" height="{BH + 8}" fill="#eee" stroke="#ccc" stroke-dasharray="3,3"/>')
            text(cx + 28, y0 + 58, label, 11, '#555', 'normal', 'middle')
            cx += 60
    end = cx
    text(24, y0 + 20, title, 18, '#111', 'bold')
    text(OBX, y0 + 62, 'obeyed (that way alone,', 12, '#555'); text(OBX, y0 + 77, '3 runs)', 12, '#555')
    for i, (name, effect, fn, kind, fk, rk) in enumerate(rows):
        y = y0 + 40 + BH + 22 + i * RH + RH / 2
        col = {'ok': G, 'wait': Y, 'wake': B, 'no': RD}[kind]
        out.append(f'<line x1="24" y1="{y - RH / 2 + 3}" x2="{OBX + 200}" y2="{y - RH / 2 + 3}" stroke="#eee"/>')
        text(24, y - 3, effect, 15, col, 'bold'); text(24, y + 14, fn, 12, '#666', 'normal', 'start', 'DejaVu Sans Mono, monospace')
        fx = x[fk]
        out.append(f'<circle cx="{fx}" cy="{y}" r="5" fill="{col}"/>')
        if kind == 'no':
            out.append(f'<line x1="{fx + 8}" y1="{y}" x2="{fx + 40}" y2="{y}" stroke="{col}" stroke-width="2" stroke-dasharray="4,3"/>')
            out.append(f'<text x="{fx + 52}" y="{y + 7}" font-size="22" font-weight="bold" fill="{col}">X</text>')
            if rk: text(fx + 76, y + 5, rk, 13, col)
        else:
            rx = x[rk] + 6
            out.append(f'<line x1="{fx + 6}" y1="{y}" x2="{rx - 8}" y2="{y}" stroke="{col}" stroke-width="3"/>')
            out.append(f'<polygon points="{rx},{y} {rx - 11},{y - 6} {rx - 11},{y + 6}" fill="{col}"/>')
            text(rx + 14, y + 5, ("read when it resumes" if name == 'hSendDone' else f"read at request {rk}") if isinstance(rk, int) else '', 12, col)
        text(OBX, y + 5, solo_txt(name) if name else '', 14, '#111')
    return end, y0 + 40 + BH + 22 + len(rows) * RH

# ---- MAIN lane: turn 1 = requests 1..8, the task ends, request 9 = the prompt that waited, idle, request 10 = the prompt that woke it
ml = L['main']
def lbl(i): return (ml[i - 1] if i - 1 < len(ml) else '')[:9]
mcols = [(i, lbl(i)) for i in range(1, 9)] + [('end', 'task ends'), (9, lbl(9)), ('idle', 'IDLE'), (10, lbl(10))]
def f(n): return mode(R[n]['fired_step'])
def r(n): return mode(R[n]['read_request'])
mrows = [
    ('append', 'read at the next step, mid-task', '$.session.append  (a user row)', 'ok', f('append'), r('append')),
    ('submitNow', 'read at the next step, mid-task', '$.prompt.submit({ wait: false })', 'ok', f('submitNow'), r('submitNow')),
    ('submitWait', 'waits: starts its own turn after the task', '$.prompt.submit()  (default wait)', 'wait', f('submitWait'), r('submitWait')),
    ('context', 'read at the next step, mid-task', 'hint after a tool result  (tool.call, context)', 'ok', f('context'), r('context')),
    ('attachment', 'read at the next step, mid-task', "line in Claude Code's own note  (prompt.attachment)", 'ok', f('attachment'), r('attachment')),
    ('send', 'never arrives', '$.session.send  (to the agent itself)', 'no', f('send'), 'refused'),
    ('appendIdle', 'waits for the next turn; does not wake it', '$.session.append  while idle', 'wait', 'idle', r('appendIdle')),
    ('sendIdle', 'never arrives', '$.session.send  while idle', 'no', 'idle', 'refused'),
    ('submitIdle', 'wakes the idle agent: its own turn at once', '$.prompt.submit({ wait: false })  while idle', 'wake', 'idle', r('submitIdle')),
]
text(24, 28, 'When does each way of giving the agent text reach it?  Real run, Haiku, interactive window.  Boxes = requests to the model. Dot = the mod fired. Arrow = first request that read it.', 15, '#111', 'bold')
end, y = lane('MAIN AGENT', 40, mcols, mrows, '#dbeafe')

# ---- HELPER lane
hl = L['helper']
def hlbl(i): return (hl[i - 1] if i - 1 < len(hl) else '')[:9]
hmax = max(6, min(8, len(hl)))
hread = mode(R['hSendDone']['read_request']) or hmax + 1
hcols = [(i, hlbl(i)) for i in range(1, hmax + 1)] + [('fin', 'finished'), (hmax + 1, 'resumed')]
def hf(n): return mode(R[n]['fired_step'])
def hr(n): return mode(R[n]['read_request'])
sub = {i + 1: 0 for i in range(0)}
hrows = [
    ('hTask', "read at the helper's first step", 'order in the helper task  (tool.call on Agent)', 'ok', 1, 1),
    ('hContext', "read at the helper's next step", 'hint after a tool result  (tool.call, context)', 'ok', 1, hr('hContext')),
    ('hAttachment', "read at the helper's next step", "line in the helper's own note  (prompt.attachment)", 'ok', 2, hr('hAttachment')),
    ('hAppend', "read at the helper's next step", '$.session.append  with the helper agentId', 'ok', 2, hr('hAppend')),
    ('hSendLive', "read at the helper's next step", '$.session.send  to the helper agentId, while it runs', 'ok', 3, hr('hSendLive')),
    ('hSubmit', 'never reaches the helper', '$.prompt.submit  (starts a MAIN-agent turn, main request %s)' % hr('hSubmit'), 'no', 3, 'main request %s' % hr('hSubmit')),
    ('hSendDone', 'wakes the finished helper, and the main agent too', '$.session.send  to the finished helper', 'wake', 'fin', hmax + 1),
]
end2, y2 = lane('HELPER (sub-agent)', y + 30, hcols, hrows, '#fde7c7')
# fix the dot positions for helper rows: fire at the START of request (index) as the mod's hook runs there
W = OBX + 230
svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{int(y2 + 30)}" viewBox="0 0 {W} {int(y2 + 30)}"><rect width="100%" height="100%" fill="#fff"/>' + ''.join(out) + '</svg>'
open(os.path.join(D, 'timeline.svg'), 'w').write(svg)
exe = glob.glob(os.path.expanduser('~/.cache/ms-playwright/chromium_headless_shell-1248/*/chrome-headless-shell'))[0]
open(os.path.join(D, 'timeline.html'), 'w').write(f'<!doctype html><body style="margin:0">{svg}</body>')
subprocess.run([exe, '--no-sandbox', '--hide-scrollbars', '--screenshot=' + os.path.join(D, 'timeline.png'), f'--window-size={W},{int(y2 + 30)}', 'file://' + os.path.join(D, 'timeline.html')], capture_output=True)
print('wrote timeline.png', W, int(y2 + 30))
