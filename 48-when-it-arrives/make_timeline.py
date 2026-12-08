#!/usr/bin/env python3
"""Usage: python3 -I make_timeline.py -> reads results.json, writes timeline.html and timeline.png (Chromium headless)."""
import glob, html, json, os, subprocess
D = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(D, 'results.json')))

def rng(xs):
    xs = [x for x in xs if x is not None]
    if not xs: return '-'
    return str(xs[0]) if len(set(xs)) == 1 else f'{min(xs)}-{max(xs)}'

def cell(name, kind, text):  # a chip
    cls = {'ok': 'g', 'wait': 'y', 'wake': 'c', 'no': 'r', 'na': 'n'}[kind]
    return f'<td class="{cls}">{html.escape(text)}</td>'

def obey(name):
    o = R[name]; return f"{o['obeyed']} of {o['runs']}"

def lane(name, never=False, hide_wake=True):
    o = R[name]
    if never: return cell(name, 'no', 'never arrives') + '<td>-</td><td>-</td><td>-</td>'
    return None

rows = []  # (function words, small name, main cells, helper cells)
def arrive(name, idle=False):
    o = R[name]; return f"step {rng(o['fired_step'])}", f"request {rng(o['read_request'])}", o

def mid(name):
    o = R[name]; f, r, _ = arrive(name)
    return cell(name, 'ok', f'read at the next step, mid-task') + f'<td>{f}</td><td>{r}</td><td>no</td><td>{obey(name)}</td>'

def mk(name, kind, when, wakes='no'):
    o = R[name]; f, r, _ = arrive(name)
    return cell(name, kind, when) + f'<td>{f}</td><td>{r}</td><td>{wakes}</td><td>{obey(name)}</td>'

na = lambda t: '<td class="n" colspan="5">' + html.escape(t) + '</td>'
never = lambda name: '<td class="r">never arrives (refused)</td>' + f"<td>step {rng(R[name]['fired_step'])}</td><td>never</td><td>no</td><td>-</td>"

rows.append(('add a row to the history', '$.session.append, user row', mid('append'), mid('hAppend')))
rows.append(('send a prompt now, do not wait', '$.prompt.submit({ wait: false })', mid('submitNow'), '<td class="r">never reaches the helper: starts a main-agent turn</td>' + f"<td>step {rng(R['hSubmit']['fired_step'])}</td><td>main request {rng(R['hSubmit']['read_request'])}</td><td>-</td><td>-</td>"))
rows.append(('send a prompt, default wait', '$.prompt.submit()', mk('submitWait', 'wait', 'waits: starts its own turn after the task ends'), na('not measured: a prompt cannot name a helper')))
rows.append(('hint after a tool result', 'tool.call, context', mid('context'), mid('hContext')))
rows.append(("a line in Claude Code's own note", 'prompt.attachment', mid('attachment'), mid('hAttachment')))
rows.append(('message to the agent', '$.session.send', never('send'), mk('hSendLive', 'ok', "read at the helper's next step, mid-task")))
rows.append(("the helper's start task", 'tool.call on Agent', na('no such thing for the main agent'), mk('hTask', 'ok', "read at the helper's first step")))
rows.append(('row added while the agent is idle', '$.session.append', mk('appendIdle', 'wait', 'waits in the history until the next turn', 'does not wake it'), na('not measured')))
rows.append(('message while idle', '$.session.send', never('sendIdle'), '<td class="c" colspan="2">wakes the finished helper</td>' + f"<td>request {rng(R['hSendDone']['read_request'])}</td><td>wakes the main agent too: {sum(1 for x in R['hSendDone']['woke_main'] if x)} of {len(R['hSendDone']['woke_main'])}</td><td>{obey('hSendDone')}</td>"))
rows.append(('prompt while idle', '$.prompt.submit({ wait: false })', mk('submitIdle', 'wake', 'wakes it: its own turn at once', 'yes'), na('-')))

head = '''<tr><th rowspan="2" class="fn">What the mod calls</th><th colspan="5" class="lm">MAIN AGENT</th><th colspan="5" class="lh">HELPER (sub-agent)</th></tr>
<tr><th>when it reaches the agent</th><th>fired at</th><th>read at</th><th>wakes it?</th><th>obeyed</th><th>when it reaches the agent</th><th>fired at</th><th>read at</th><th>wakes it?</th><th>obeyed</th></tr>'''
body = ''.join(f'<tr><td class="fn"><b>{html.escape(a)}</b><br><span>{html.escape(b)}</span></td>{m}{h}</tr>' for a, b, m, h in rows)
doc = f'''<!doctype html><meta charset="utf-8"><style>
body{{font:14px/1.3 "DejaVu Sans",sans-serif;background:#fff;margin:14px;color:#111}}
h1{{font-size:18px;margin:0 0 4px}} p{{margin:2px 0 8px;color:#333}}
table{{border-collapse:collapse;width:100%}} th,td{{border:1px solid #bbb;padding:5px 7px;text-align:left;vertical-align:top}}
th{{background:#eee}} th.lm{{background:#dbeafe}} th.lh{{background:#fde7c7}} td.fn span{{color:#666;font-size:12px;font-family:monospace}}
td.g{{background:#d9f2d9}} td.y{{background:#fff3b8}} td.c{{background:#c9ecf5}} td.r{{background:#f8cfcf}} td.n{{background:#eee;color:#555}}
</style><h1>When does each way of giving the agent text reach it?</h1>
<p>Step = one request to the model. "Fired at" = the mod called it. "Read at" = the first request whose input held the text (from the agent's own transcript). Green: mid-task, at the next step. Yellow: waits for a new turn. Blue: wakes an idle agent. Red: never arrives. Obeyed = the agent's final answer ended with the ordered line. 3 runs, Haiku, real window.</p>
<table>{head}{body}</table>'''
open(os.path.join(D, 'timeline.html'), 'w').write(doc)
exe = glob.glob(os.path.expanduser('~/.cache/ms-playwright/chromium_headless_shell-1248/*/chrome-headless-shell'))[0]
subprocess.run([exe, '--no-sandbox', '--hide-scrollbars', '--screenshot=' + os.path.join(D, 'timeline.png'), '--window-size=1700,760', 'file://' + os.path.join(D, 'timeline.html')], capture_output=True)
print('wrote timeline.png')
