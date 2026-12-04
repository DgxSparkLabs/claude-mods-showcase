#!/usr/bin/env python3
"""Records scripts/NAME.json with runner/record.py's Run, then writes docs/gallery/NAME/{recording,before,after}.svg.
Usage: rec.py NAME [--rows N]. A step {"mark": "after"} sets the moment of after.svg (default: the end);
before.svg is the moment just before the first `/show NAME` is typed (plain Claude Code)."""
import json, shutil, subprocess, sys, tempfile, time
from pathlib import Path
H = Path(__file__).resolve().parents[2]
src = (H / 'runner/record.py').read_text().replace('\nmain()\n', '\n')
exec(compile(src, 'record.py', 'exec'))
HERE = H / 'runner'
name = sys.argv[1]; rows = int(sys.argv[sys.argv.index('--rows') + 1]) if '--rows' in sys.argv else 28
G = H / 'gallery/blocks'
F = Path(tempfile.mkdtemp(prefix='gal-'))
(F / 'mod').symlink_to(G / 'mod'); (F / 'seed').symlink_to(G / 'seed')
steps = json.loads((G / f'scripts/{name}.json').read_text())
t0 = time.time(); marks = {}
r = Run(F, 'haiku', 100, rows)
try:
    for st in steps:
        if 'mark' in st: marks[st['mark']] = time.time() - t0; continue
        if st.get('text', '') == f'/show {name}' and 'before' not in marks: marks['before'] = time.time() - t0
        r.step(st)
    time.sleep(1.5); marks.setdefault('after', time.time() - t0 - 1.0)
finally:
    r.close()
time.sleep(1.5)
print('cast', r.cast, r.cast.exists())
keep = F / 'run.cast'
shutil.copy(r.cast, keep); r.cast = keep
out = H / 'docs/gallery' / name; out.mkdir(parents=True, exist_ok=True)
# the pipe started a little after t0 (Run starts it before the first step): measure the offset from the cast itself
def c2s(*a): 
    p = subprocess.run([C2S, 'capture', '--in', str(r.cast), *a], capture_output=True, text=True)
    if p.returncode: raise SystemExit('console2svg failed: ' + (p.stderr or p.stdout)[-300:])
c2s('-v', '--fps', '4', '--timing', 'realtime', '-o', str(out / 'recording.svg'))
for k in ('before', 'after'):
    c2s('--time', f"{marks[k]:.2f}", '-o', str(out / f'{k}.svg'))
for f in ('recording', 'before', 'after'): print(f, (out / f'{f}.svg').stat().st_size)
print(r.screen() if False else '')
