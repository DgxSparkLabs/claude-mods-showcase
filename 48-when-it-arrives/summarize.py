#!/usr/bin/env python3
"""Usage: python3 -I summarize.py RUN_DIR [RUN_DIR ...] -> prints the measured table (markdown) and writes results.json.
Each RUN_DIR holds when.log (the mod's log), main.jsonl (the agent's transcript) and subagents/ (the helper's transcripts)."""
import glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analyze import run  # noqa: E402

ORDER = ['append', 'submitNow', 'submitWait', 'context', 'attachment', 'send', 'appendIdle', 'sendIdle', 'submitIdle',
         'hTask', 'hContext', 'hAppend', 'hAttachment', 'hSendLive', 'hSubmit', 'hSendDone']

def tm(s):
    h, m, x = s.split(':'); return int(h) * 3600 + int(m) * 60 + int(x)

def one(d):
    log = open(os.path.join(d, 'when.log')).read().splitlines()
    res = json.loads(run(os.path.join(d, 'when.log'), os.path.join(d, 'main.jsonl')))
    rows = {}
    for f in res['fires']:
        n = f['name']
        m = re.search(r'at_(?:main_)?step=(\d+)', f['fired']); hs = re.search(r'at_helper_step=(-?\d+)', f['fired'])
        helper = n.startswith('h')
        want = 'helper' if helper and n != 'hSubmit' else 'main'
        hit = [x for x in f['found'] if x['where'] == want]
        r = {'word': f['word'], 'fired_step': int(hs.group(1)) if hs else (int(m.group(1)) if m else None), 'fired_time': f['fired_time'],
             'read_request': hit[0]['read_at_request'] if hit else None, 'row': hit[0]['row_kind'] if hit else None,
             'obeyed': bool(hit and hit[0]['used_in_answer']), 'result': f.get('result')}
        if n == 'hSubmit': r['reached_helper'] = any(x['where'] == 'helper' for x in f['found'])
        rows[n] = r
    # wake: did a turn start by itself after the fire?
    ts = [(tm(l.split()[0]), l) for l in log]
    def started_after(name, within):
        t0 = rows[name]['fired_time'] if name in rows else None
        if not t0: return None
        a = tm(t0)
        return any('TURN-START' in l and a <= t <= a + within for t, l in ts)
    if 'appendIdle' in rows:
        # the 10 s after the idle fire: did any turn start by itself? (the prompt that wakes it comes after the 10 s)
        a = tm(rows['appendIdle']['fired_time']); b = tm(rows['submitIdle']['fired_time']) if 'submitIdle' in rows else a + 10
        rows['appendIdle']['woke'] = any('TURN-START' in l and a <= t < b for t, l in ts)
        if 'sendIdle' in rows: rows['sendIdle']['woke'] = rows['appendIdle']['woke']
    if 'submitIdle' in rows: rows['submitIdle']['woke'] = started_after('submitIdle', 3)
    if 'hSendDone' in rows:
        a = tm(rows['hSendDone']['fired_time'])
        rows['hSendDone']['woke_main'] = any('TURN-START' in l and a <= t <= a + 4 for t, l in ts)
    return rows

def labels(d):
    """Per request of the main agent and of the (first) helper: what it did (the tool it called, or 'answer')."""
    def per(path):
        out, seen = [], {}
        for l in open(path):
            try: r = json.loads(l)
            except Exception: continue
            m = r.get('message')
            if r.get('type') != 'assistant' or not isinstance(m, dict): continue
            i = m.get('id')
            if i not in seen: seen[i] = len(out); out.append('')
            for c in m.get('content', []):
                if isinstance(c, dict) and c.get('type') == 'tool_use': out[seen[i]] = c.get('name', '').replace('mcp__', '')
                elif isinstance(c, dict) and c.get('type') == 'text' and not out[seen[i]]: out[seen[i]] = 'answer'
        return out
    subs = sorted(glob.glob(os.path.join(d, 'subagents', 'agent-*.jsonl')))
    return {'main': per(os.path.join(d, 'main.jsonl')), 'helper': per(subs[0]) if subs else []}

def solo(dirs):
    """Obeyed per way, measured with only that way firing: {name: [True/False per run]}."""
    res = {}
    for d in dirs:
        name = os.path.basename(d).rsplit('_', 1)[0]
        r = one(d).get(name)
        if r: res.setdefault(name, []).append({'obeyed': r['obeyed'], 'read': r['read_request'], 'woke': r.get('woke'), 'woke_main': r.get('woke_main')})
    return res

if __name__ == '__main__':
    solo_dirs = sorted(glob.glob(os.environ['SOLO'] + '/*_[0-9]')) if os.environ.get('SOLO') else []
    solo_res = solo([d for d in solo_dirs if os.path.exists(os.path.join(d, 'when.log'))])
    runs = [one(d) for d in sys.argv[1:]]
    out = {}
    for n in ORDER:
        rs = [r.get(n) for r in runs if r.get(n)]
        out[n] = {'runs': len(rs), 'word': rs[0]['word'] if rs else None,
                  'fired_step': [r['fired_step'] for r in rs], 'read_request': [r['read_request'] for r in rs], 'row': sorted({str(r['row']) for r in rs}),
                  'obeyed': sum(1 for r in rs if r['obeyed']), 'woke': [r.get('woke') for r in rs if 'woke' in r], 'woke_main': [r.get('woke_main') for r in rs if 'woke_main' in r],
                  'reached_helper': [r.get('reached_helper') for r in rs if 'reached_helper' in r], 'result': (rs[0].get('result') or '')[:90] if rs else '', 'solo': solo_res.get(n, [])}
    out['_labels'] = labels(sys.argv[1]); out['_solo'] = solo_res
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results.json'), 'w'), indent=1)
    for n in ORDER:
        o = out[n]; print(n, o['word'], 'fired', o['fired_step'], 'read', o['read_request'], o['row'], 'obeyed', f"{o['obeyed']}/{o['runs']}", 'woke', o['woke'], o['woke_main'], o['reached_helper'], o['result'][:60])
