# Prints, from the newest Claude Code transcript of this folder, the stored row of the note the mod changed.
import glob, json, os
d = os.path.expanduser('~/.claude/projects/' + os.getcwd().replace('/', '-').replace('.', '-'))
f = max(glob.glob(d + '/*.jsonl'), key=os.path.getmtime)
for line in open(f):
    if 'After each file you write' not in line: continue
    r = json.loads(line)
    if r.get('type') != 'attachment': continue
    print('transcript row: type=%s   attachment type=%s   textRewritten=%s' % (r['type'], r['attachment']['type'], json.dumps(r.get('textRewritten', {}).get('by'))))
    print('what the agent read (the end of the note):')
    text = r['rendered'][0]['content'].rstrip().splitlines()
    print("  | ... (the engine's own text comes first)")
    for t in text[-2:]: print('  | ' + t[:100])
    break
