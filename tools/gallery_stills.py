#!/usr/bin/env python3
"""Turns one raw console2svg recording of a screen spot into the three files of its gallery folder.

Usage: python3 tools/gallery_stills.py RAW.svg OUT_DIR NAME [--hold 8] [--before-at SEC] [--after-at SEC]

Writes OUT_DIR/recording.svg (the animation, paused HOLD seconds on the AFTER state so the framed
element stays on screen), OUT_DIR/before.svg and OUT_DIR/after.svg (single frames, not animated).
The AFTER state is the last one that shows the label "◀" (else the last frame of the recording).
The BEFORE state is the one just before "/show NAME" is typed. --before-at / --after-at give the
second (in the raw recording) when the default pick is wrong; `--list` prints every state.
"""
import argparse, re, sys
import xml.etree.ElementTree as ET

S = 'http://www.w3.org/2000/svg'
ns = '{%s}' % S
ET.register_namespace('', S)
ET.register_namespace('xlink', 'http://www.w3.org/1999/xlink')
MARK = 'gallery-hold'


def load(path):
    root = ET.parse(path).getroot()
    rows = {}
    for d in root.iter(ns + 'defs'):
        for g in d:
            if g.get('id', '').startswith('c2r'):
                rows[g.get('id')] = ''.join(''.join(t.itertext()) for t in g.iter(ns + 'text')).rstrip()
    top = root[-1][0]
    return root, rows, top


def visible(e, t):
    a = e.find(ns + 'animate')
    if a is None:
        return e.get('display', 'inline') != 'none'
    cur = a.get('values').split(';')[0]
    for k, v in zip(a.get('keyTimes').split(';'), a.get('values').split(';')):
        if float(k) <= t:
            cur = v
    return cur != 'none'


def states(root, rows, top):
    anims = [a for e in top for a in e.findall(ns + 'animate')]
    dur = float(anims[0].get('dur')[:-1])
    ts = sorted({0.0} | {float(x) for a in anims for x in a.get('keyTimes').split(';')})
    out = []
    for t in ts:
        lines = sorted((float(e.get('y', 0)), rows.get(e.get('href', '#')[1:], ''))
                       for e in top if e.tag == ns + 'use' and visible(e, t))
        out.append((t * dur, '\n'.join(l for _, l in lines if l.strip())))
    return dur, out


def freeze(path, out, t_frac):
    root, rows, top = load(path)
    for e in list(top):
        if not visible(e, t_frac):
            top.remove(e)
            continue
        a = e.find(ns + 'animate')
        if a is not None:
            e.remove(a)
        if e.get('display') == 'none':
            del e.attrib['display']
    ET.ElementTree(root).write(out, encoding='unicode', xml_declaration=False)


def stretch(path, out, dur, pause_at, hold):
    root, rows, top = load(path)
    nd = dur + hold
    for a in root.iter(ns + 'animate'):
        ks = []
        for k in a.get('keyTimes').split(';'):
            t = float(k) * dur
            ks.append('%.6f' % ((t + hold if t >= pause_at - 1e-9 and t > 0 else t) / nd))
        a.set('keyTimes', ';'.join(ks))
        a.set('dur', '%gs' % round(nd, 3))
    root.insert(0, ET.Comment(' %s: paused %gs on the AFTER state at %.2fs of the raw recording ' % (MARK, hold, pause_at)))
    ET.ElementTree(root).write(out, encoding='unicode')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('raw'); ap.add_argument('outdir'); ap.add_argument('name')
    ap.add_argument('--hold', type=float, default=8.0)
    ap.add_argument('--before-at', type=float); ap.add_argument('--after-at', type=float)
    ap.add_argument('--list', action='store_true')
    ap.add_argument('--script', help='the item script (JSON): used to find the same moment in the first, plain run')
    a = ap.parse_args()
    if MARK in open(a.raw, encoding='utf-8').read(400):
        sys.exit('already processed: ' + a.raw)
    root, rows, top = load(a.raw)
    dur, st = states(root, rows, top)
    if a.list:
        for t, x in st:
            print('--- %.2f' % t); print('\n'.join(x.splitlines()[-4:]))
        return
    def idx_at(sec):
        return max(i for i, (t, _) in enumerate(st) if t <= sec + 1e-6)
    flat = [x.replace(' ', '').replace('\xa0', '').lower() for _, x in st]
    hide = [i for i, x in enumerate(flat) if 'show' + a.name.lower() + 'hide' in x]
    lim = hide[0] if hide else len(st)  # a later "hide" run is not the AFTER state
    if a.after_at is not None:
        ia = idx_at(a.after_at)
    else:
        ms = [i for i in range(lim) if '◀' in st[i][1]]
        ia = ms[-1] if ms else lim - 1
    typed = 'show' + a.name.lower()
    ty = [i for i, x in enumerate(flat) if typed in x]
    ib = (ty[0] - 1) if ty and ty[0] > 0 else 0
    if a.script and ty:  # same moment in the plain run: offset from the prompt typed, first run vs second run
        import json
        steps = json.load(open(a.script))
        pr = [x['text'] for x in steps if x.get('type') == 'text' and not x['text'].startswith('/')]
        if pr:
            pre = pr[0].replace(' ', '').lower()[:24]
            c1 = [i for i, x in enumerate(flat) if x.count(pre) >= 1]
            c2 = [i for i, x in enumerate(flat) if i > ty[0] and x.count(pre) >= 2]
            if c1 and c2 and st[ia][0] >= st[c2[0]][0]:
                ib = idx_at(st[c1[0]][0] + st[ia][0] - st[c2[0]][0])
    if a.before_at is not None:
        ib = idx_at(a.before_at)
    pause = st[ia + 1][0] if ia + 1 < len(st) else dur
    import os
    os.makedirs(a.outdir, exist_ok=True)
    freeze(a.raw, os.path.join(a.outdir, 'before.svg'), (st[ib][0] + 1e-4) / dur)
    freeze(a.raw, os.path.join(a.outdir, 'after.svg'), (st[ia][0] + 1e-4) / dur)
    stretch(a.raw, os.path.join(a.outdir, 'recording.svg'), dur, pause, a.hold)
    print('%s: before at %.2fs, after at %.2fs, hold %gs from %.2fs (raw length %.1fs)' % (a.name, st[ib][0], st[ia][0], a.hold, pause, dur))


main()
