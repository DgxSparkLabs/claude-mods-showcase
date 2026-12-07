#!/usr/bin/env python3
"""Records a scripted Claude Code session in tmux to <feature>/recording.svg (console2svg).
Usage: record.py FEATURE_DIR [--model haiku] [--env KEY=VAL ...] [--cols 110] [--rows 32] [--fps 5] [--keep]
FEATURE_DIR holds: mod/ (the plugin), script.json (steps), seed/ (optional files copied into the demo folder).
Steps: {"type": "text", "text": "..."} types a line and presses Enter | {"keys": "Down Enter"} tmux key names |
{"wait_idle": true} | {"sleep": 2.5} | {"wait_text": "TEXT", "timeout": 300} waits until TEXT is on screen | {"pane2": "shell cmd"} runs a command in the demo folder in a hidden second tmux window."""
import argparse, json, os, re, shutil, subprocess, sys, tempfile, time, uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
C2S = shutil.which('console2svg') or os.path.expanduser('~/.local/bin/console2svg')

def sh(*a, **k): return subprocess.run(a, capture_output=True, text=True, **k)

class Run:
    def __init__(s, feature, model, cols, rows, env=(), args='', cmd=''):
        s.feature, s.cols, s.rows = Path(feature).resolve(), cols, rows
        s.name = f'showcase-{os.getpid()}-{uuid.uuid4().hex[:4]}'  # unique: never collides, and we kill only this one
        s.dir = Path(tempfile.mkdtemp(prefix='demo-', dir='/tmp'))
        sh('git', 'init', '-q', str(s.dir))
        seed = s.feature / 'seed'
        if seed.is_dir(): shutil.copytree(seed, s.dir, dirs_exist_ok=True)
        s.cast = Path(tempfile.mkdtemp(prefix='cast-')) / 'run.cast'
        cmd0 = cmd
        mflag = f'--model {model}' if model else ''
        eflag = ''.join(f'{e} ' for e in env)  # --env KEY=VAL: set for the claude process, e.g. a mode switch a mod reads
        cmd = cmd and f'FEATURE={s.feature} {cmd}' or f'DISABLE_AUTOUPDATER=1 {eflag}claude {mflag} {args} --plugin-dir {s.feature / "mod"}'
        sh('tmux', 'new-session', '-d', '-s', s.name, '-x', str(cols), '-y', str(rows), '-c', str(s.dir), 'sleep 1; ' + cmd)
        sh('tmux', 'pipe-pane', '-t', f'={s.name}:', f'python3 {HERE / "pipe.py"} {s.cast} {cols} {rows}')
        if not cmd0: s.trust_and_wait()

    def screen(s): return sh('tmux', 'capture-pane', '-t', f'={s.name}:0', '-p').stdout
    def keys(s, *k): sh('tmux', 'send-keys', '-t', f'={s.name}:0', *k)

    def input_box(s, sc=None):  # the prompt line with the arrow, once the UI has drawn the input box
        return [l for l in (sc or s.screen()).splitlines() if l.strip().startswith('❯') or l.strip().startswith('>') and '│' in l]

    def trust_and_wait(s):
        for _ in range(90):
            sc = s.screen()
            if 'trust this folder' in sc.lower() and 'No, exit' in sc:
                # Down can be dropped and Enter then hits "No, exit": press Down until the cursor is on Yes.
                for _ in range(6):
                    if any(l.strip().startswith('❯') and 'Yes, I trust' in l for l in s.screen().splitlines()): break
                    s.keys('Down'); time.sleep(.7)
                s.keys('Enter'); time.sleep(2); continue
            if s.input_box(sc) and s.stable(1.5): return  # start race: only type once the input box is drawn and the screen stopped changing
            time.sleep(1)
        raise RuntimeError('claude did not reach the prompt:\n' + s.screen())

    def stable(s, secs):  # the pane did not change for secs
        a = s.screen(); end = time.time() + secs
        while time.time() < end:
            time.sleep(.3)
            if s.screen() != a: return False
        return True

    def idle(s):
        sc = s.screen()
        return bool(s.input_box(sc)) and 'esc to interrupt' not in sc and 'Esc to interrupt' not in sc

    def wait_idle(s, timeout=120):
        end = time.time() + timeout
        while time.time() < end:
            if s.idle() and s.stable(2.5) and s.idle(): return True  # text typed mid-turn merges into the turn, so wait first
            time.sleep(1)
        return False

    def type(s, text):
        if not s.wait_idle(): raise RuntimeError('never idle before typing')
        s.keys('-l', text); time.sleep(.5); s.keys('Enter')

    def step(s, st):
        if 'type' in st or 'text' in st:
            s.type(st['text'] if 'text' in st else st['type'])
        elif 'keys' in st:
            for k in st['keys'].split(): s.keys(k); time.sleep(.4)
        elif st.get('wait_idle'): s.wait_idle(st.get('timeout', 120)); time.sleep(1)  # a turn needs a moment to start before idle can be judged
        elif 'wait_text' in st:
            end = time.time() + st.get('timeout', 300)
            while time.time() < end and st['wait_text'] not in s.screen(): time.sleep(1)
        elif 'sleep' in st: time.sleep(float(st['sleep']))
        elif 'pane2' in st: sh('tmux', 'new-window', '-d', '-t', f'={s.name}:', '-c', str(s.dir), st['pane2'])
        else: raise ValueError(f'unknown step {st}')

    def close(s): sh('tmux', 'kill-session', '-t', f'={s.name}')  # exact name only

def squeeze(cast, max_gap, slow_first, hold):
    """Long waits (a slow check printing a row every minute) are cut to max_gap seconds, except the first slow_first long waits, which stay (up to 8 s each). hold = seconds the last screen stays."""
    lines = cast.read_text().splitlines()
    out, t_new, t_old, kept = [lines[0]], 0.0, 0.0, 0
    for ln in lines[1:]:
        t, k, d = json.loads(ln)
        gap = t - t_old; t_old = t
        if gap > max_gap:
            if kept < slow_first: kept += 1; gap = min(gap, 8.0)
            else: gap = max_gap
        t_new += gap
        out.append(json.dumps([round(t_new, 4), k, d]))
    if hold: out.append(json.dumps([round(t_new + hold, 4), 'o', '\x1b[0m']))
    cast.write_text('\n'.join(out) + '\n')

def render(cast, out, fps):
    time.sleep(1.5)  # let pipe.py flush the last bytes
    if not cast.exists() or cast.stat().st_size < 200: raise RuntimeError('recording empty')
    r = sh(C2S, 'capture', '--in', str(cast), '-v', '--fps', str(fps), '--timing', 'realtime', '-o', str(out))
    if r.returncode: raise RuntimeError('console2svg failed: ' + (r.stderr or r.stdout)[-300:])

def main():
    p = argparse.ArgumentParser(); p.add_argument('feature'); p.add_argument('--model', default='haiku')
    p.add_argument('--claude-args', default='', help='extra flags for claude, e.g. --permission-mode default'); p.add_argument('--env', action='append', default=[]); p.add_argument('--cmd', default='', help='run this shell command in the pane instead of claude (e.g. bash demo.sh); script.json then needs no prompt steps'); p.add_argument('--max-gap', type=float, default=0, help='cut every wait between screen updates to this many seconds (0 = real time)'); p.add_argument('--slow-first', type=int, default=0, help='with --max-gap: keep this many first long waits'); p.add_argument('--hold', type=float, default=0, help='with --max-gap: seconds the last screen stays'); p.add_argument('--script', default='script.json', help='steps file inside FEATURE_DIR'); p.add_argument('--out', default='recording.svg', help='output svg name inside FEATURE_DIR'); p.add_argument('--cols', type=int, default=110); p.add_argument('--rows', type=int, default=32); p.add_argument('--fps', type=int, default=5)
    a = p.parse_args()
    steps = json.loads((Path(a.feature) / a.script).read_text())
    r = Run(a.feature, a.model, a.cols, a.rows, a.env, a.claude_args, a.cmd)
    try:
        for st in steps: r.step(st)
        time.sleep(1.5)
    finally:
        final = r.screen(); r.close()
    if a.max_gap: squeeze(r.cast, a.max_gap, a.slow_first, a.hold)
    render(r.cast, Path(a.feature).resolve() / a.out, a.fps)
    print('recorded', Path(a.feature).resolve() / a.out); print('final screen:\n' + final)

main()
