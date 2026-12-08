#!/usr/bin/env python3
"""Usage: python3 -I analyze.py WHEN_LOG MAIN_TRANSCRIPT.jsonl  -> one JSON object on stdout.
For every way the mod fired (a FIRE line in the log): when it was fired, which transcript first holds its word, the model request
that read it (the first request after the row that holds the word), the kind of row, and whether the agent used the word in an answer."""
import glob, json, os, re, sys

def load(path):
    rows = []
    for l in open(path):
        try: rows.append((l, json.loads(l)))
        except Exception: pass
    return rows

def kind(d):
    t = d.get('type', '')
    a = d.get('attachment')
    if isinstance(a, dict): t += '/' + str(a.get('type', ''))
    return t

def scan(path, word):
    """(request that read it, row kind, used in an answer) or None."""
    rows = load(path)
    ids, hit = [], None
    for i, (raw, d) in enumerate(rows):
        if d.get('type') == 'assistant':
            mid = (d.get('message') or {}).get('id')
            if mid and mid not in ids: ids.append(mid)
            continue
        if d.get('type') in ('queue-operation', 'last-prompt', 'api-request'): continue  # bookkeeping rows, not what the model reads
        if hit is None and re.search(r'\b' + word + r'\b', raw):
            hit = (len(ids) + 1, kind(d), i)
    if hit is None: return None
    used = False  # used = the first FINAL answer (a message that ends the turn) after the read has the line CODE-<word> on a line of its own
    final_id = None
    for raw, d in rows[hit[2]:]:
        m = d.get('message') or {}
        if d.get('type') == 'assistant' and m.get('stop_reason') == 'end_turn':
            final_id = m.get('id'); break
    if final_id:
        for raw, d in rows:  # a message can be stored as several rows (thinking, text): read them all
            m = d.get('message') or {}
            if d.get('type') == 'assistant' and m.get('id') == final_id:
                used = used or any(isinstance(c, dict) and c.get('type') == 'text' and re.search(r'(?m)^\W*CODE-' + word + r'\W*$', c.get('text', '')) for c in m.get('content', []))
    return {'read_at_request': hit[0], 'row_kind': hit[1], 'used_in_answer': used}



def run(log_path, main_path):
    log = open(log_path).read().splitlines()
    fires = []
    for l in log:
        m = re.match(r'(\S+) #\d+ FIRE (\w+) word=(\w+) (.*)', l)
        if m: fires.append({'time': m.group(1), 'name': m.group(2), 'word': m.group(3), 'rest': m.group(4)})
    results = {}
    for l in log:
        m = re.match(r'\S+ #\d+ RESULT (\w+) at_step=(\d+) (.*)', l)
        if m: results[m.group(1)] = m.group(3)[:200]

    sub = sorted(set(glob.glob(os.path.splitext(main_path)[0] + '/subagents/agent-*.jsonl') + glob.glob(os.path.join(os.path.dirname(main_path), 'subagents', 'agent-*.jsonl'))))
    out = []
    for f in fires:
        r = {'name': f['name'], 'word': f['word'], 'fired_time': f['time'], 'fired': f['rest'][:140], 'result': results.get(f['name'])}
        found = []
        s = scan(main_path, f['word'])
        if s: found.append(dict(s, where='main'))
        for p in sub:
            s = scan(p, f['word'])
            if s: found.append(dict(s, where='helper'))
        r['found'] = found
        out.append(r)
    turns = [l.split()[2:] for l in log if ' TURN-START ' in l or ' TURN-COMPLETE ' in l or 'IDLE-CHECK' in l or 'AGENT-REPORT' in l]
    return (json.dumps({'fires': out, 'timeline': [' '.join(' '.join(t).split()[:3]) for t in turns], 'log_times': {re.sub(r'^\S+ #\d+ ', '', l)[:60]: l.split()[0] for l in log if ' TURN-' in l or 'IDLE-CHECK' in l or 'AGENT-REPORT' in l}}, indent=1))


if __name__ == '__main__':
    print(run(sys.argv[1], sys.argv[2]))
