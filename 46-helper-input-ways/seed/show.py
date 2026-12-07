import re, sys, glob, json, os
# Prints the helper's own report (from its transcript), what the main agent told you, and (RUN 2) the mod's log in plain words.
def clean(s): return re.sub(r'/tmp/\S*?/(r\d)/', './', s).replace('\n', ' ')
ans, wd = sys.argv[1], os.path.realpath(sys.argv[2])
enc = re.sub(r'[/.]', '-', wd)
rep = ''
for f in glob.glob(os.path.expanduser(f'~/.claude/projects/{enc}/*/subagents/*.jsonl')):
    for l in open(f):
        try: d = json.loads(l)
        except Exception: continue
        if d.get('type') == 'assistant':
            t = ' '.join(c.get('text', '') for c in d['message']['content'] if c.get('type') == 'text').strip()
            if t: rep = t
print('What the helper itself reported (what it says the three files contain):')
for l in re.findall(r'.{1,92}(?:\s|$)', clean(rep))[:7]: print('  ' + l.strip())
print('\nWhat the main agent told you:')
for l in re.findall(r'.{1,92}(?:\s|$)', clean(open(ans).read().strip()))[:4]: print('  ' + l.strip())
if len(sys.argv) > 3:
    print("\nThe mod's log, in plain words:")
    for l in open(sys.argv[3]).read().splitlines():
        m = re.search(r'FIRE tool.call Read loop=(\S+) replacing the result', l)
        if m:
            who = 'helper' if m.group(1).startswith('helper:') else 'main agent'
            print(f'  Read hook fired in loop {m.group(1)[:15]}: file text replaced by "MARKER-RESULT-11 ... delta"')
        m = re.search(r'FIRE prompt.submit loop=(\S+)', l)
        if m: print(f'  prompt hook fired in loop {m.group(1)}: your prompt (it never fires for a helper)')
