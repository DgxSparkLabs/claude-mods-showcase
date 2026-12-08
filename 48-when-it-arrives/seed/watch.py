#!/usr/bin/env python3
"""Right-hand pane of the main view. Usage: watch.py WHEN_LOG
Shows, live, WHEN each message reaches the agent. It reads the mod's log (what was fired, at which step) and the agent's own
transcript files (the first model request after the row that holds the message), and prints one entry per message, in two lanes:
MAIN agent on the left, HELPER on the right. Colours: green = arrives mid-task, yellow = waits for a new turn, cyan = wakes the agent, red = never arrives."""
import glob, json, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from analyze import scan  # noqa: E402

LOG = sys.argv[1]
try: RES = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'results.json')))
except Exception: RES = {}
def obeyed(name):
    s = (RES.get(name) or {}).get('solo') or []
    return f' | obeyed {sum(1 for x in s if x["obeyed"])}/{len(s)} alone' if s else ''
START = time.time() - 5
PROJ = os.path.expanduser('~/.claude/projects/' + os.getcwd().replace('/', '-').replace('.', '-'))
G, Y, C, R, D, B, X = '\033[32m', '\033[33m', '\033[36m', '\033[31m', '\033[2m', '\033[1m', '\033[0m'
W = 48
# name: (lane, colour, plain words for WHEN it reaches the agent, small function name)
WHAT = {
    'append': ('main', G, 'read at next step, mid-task', '$.session.append, a user row'),
    'submitNow': ('main', G, 'read at next step, mid-task', '$.prompt.submit, wait:false'),
    'submitWait': ('main', Y, 'waits: own turn after the task', '$.prompt.submit, default wait'),
    'context': ('main', G, 'read at next step, in tool result', 'tool.call, context'),
    'attachment': ('main', G, 'read at next step, in a note', 'prompt.attachment'),
    'appendIdle': ('main', Y, 'waits in history; no wake', '$.session.append, agent idle'),
    'submitIdle': ('main', C, 'WAKES the idle agent', '$.prompt.submit, agent idle'),
    'hTask': ('helper', G, "read at helper's first step", 'tool.call on Agent, its task'),
    'hContext': ('helper', G, "read at helper's next step", 'tool.call, context'),
    'hAttachment': ('helper', G, "read at helper's next step", 'prompt.attachment'),
    'hAppend': ('helper', G, "read at helper's next step", '$.session.append, agentId'),
    'hSendLive': ('helper', G, "read at helper's next step", '$.session.send, agentId'),
    'hSubmit': ('helper', R, 'never reaches helper', '$.prompt.submit: starts a main turn'),
    'hSendDone': ('helper', C, 'WAKES helper AND main agent', '$.session.send, agentId'),
}
NEVER = {'send': ('main', '$.session.send to the agent itself'), 'sendIdle': ('main', '$.session.send, agent idle')}
shown, fired, never_shown = set(), {}, set()

def lane(kind, text1, text2, color):
    a, b = (color + text1.ljust(W)[:W] + X, D + text2.ljust(W)[:W] + X)
    blank = ' ' * W
    if kind == 'main': return f'{a} {D}|{X} {blank}\n{b} {D}|{X}'
    return f'{blank} {D}|{X} {a}\n{blank} {D}|{X} {b}'

def transcripts():
    fs = [f for f in glob.glob(PROJ + '/*.jsonl') if os.path.getmtime(f) >= START]
    if not fs: return None, []
    m = max(fs, key=os.path.getmtime)
    return m, sorted(glob.glob(m[:-6] + '/subagents/agent-*.jsonl'))

print(f'{B}{"MAIN agent".ljust(W)}{X} {D}|{X} {B}HELPER (sub-agent){X}')
print(f'{D}req = one request to the model. h req = the helper own count.{X}')
print(f'{D}Each line appears when the agent first reads that message. Capital word = its code.{X}')
print(f'{D}"obeyed x/3 alone" = the agent followed it in x of 3 runs where only it was sent.{X}')
print(f'{G}green{X}{D} = read mid-task   {X}{Y}yellow{X}{D} = waits for a new turn   {X}{C}cyan{X}{D} = wakes the agent   {X}{R}red{X}{D} = never arrives{X}')
print(D + '-' * (W * 2 + 3) + X)
sys.stdout.flush()
while True:
    try: lines = open(LOG).read().splitlines()
    except OSError: lines = []
    for l in lines:
        m = re.match(r'\S+ #\d+ FIRE (\w+) word=(\w+)', l)
        if m: fired[m.group(1)] = m.group(2)
        m = re.match(r'\S+ #\d+ RESULT (\w+) at_step=(\d+) .*"isDelivered":false', l)
        if m and m.group(1) in NEVER and m.group(1) not in never_shown:
            never_shown.add(m.group(1)); k = NEVER[m.group(1)]
            print(lane(k[0], f'{fired.get(m.group(1), "")}  never arrives (refused)', k[1], R)); sys.stdout.flush()
    main, subs = transcripts()
    if main:
        for name, word in list(fired.items()):
            if name in shown or name not in WHAT: continue
            lanekind, col, words, fn = WHAT[name]
            paths = subs if lanekind == 'helper' else [main]
            if name == 'hSubmit': paths = [main]
            for p in paths:
                try: r = scan(p, word)
                except Exception: r = None
                if r:
                    shown.add(name)
                    who = 'req' if lanekind == 'main' else ('main req' if name == 'hSubmit' else 'h req')
                    print(lane(lanekind, f'{who} {r["read_at_request"]} {word} {words}', fn + obeyed(name), col)); sys.stdout.flush()
                    break
    time.sleep(0.4)
