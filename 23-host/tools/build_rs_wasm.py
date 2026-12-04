#!/usr/bin/env python3
"""Writes mod/wasm/rs.wasm: a Reed-Solomon encoder over GF(256) (the error-correction code of QR codes), by hand, no toolchain.
Export: ecc(dataPtr, n, eccLen, outPtr) and memory. Memory map: exp 0..511, log 512..767, generator 1024.., caller data/out above 2048.
Usage: build_rs_wasm.py [OUT]   (default mod/wasm/rs.wasm next to this tool's folder)"""
import sys
from pathlib import Path

def uleb(n):
    o = b''
    while True:
        b = n & 0x7f; n >>= 7
        if n: o += bytes([b | 0x80])
        else: return o + bytes([b])

def sleb(n):
    o = b''
    while True:
        b = n & 0x7f; n >>= 7
        if (n == 0 and not b & 0x40) or (n == -1 and b & 0x40): return o + bytes([b])
        o += bytes([b | 0x80])

def c(n): return b'\x41' + sleb(n)          # i32.const
def get(i): return b'\x20' + uleb(i)
def set_(i): return b'\x21' + uleb(i)
ADD, SUB, AND, XOR, SHL, NE, EQ, LT_S, GE_S, GT_S = b'\x6a', b'\x6b', b'\x71', b'\x73', b'\x74', b'\x47', b'\x46', b'\x48', b'\x4e', b'\x4a'
LOAD8, STORE8 = b'\x2d\x00\x00', b'\x3a\x00\x00'
BLOCK, LOOP, IF, END, SELECT = b'\x02\x40', b'\x03\x40', b'\x04\x40', b'\x0b', b'\x1b'
def br(d): return b'\x0c' + uleb(d)
def br_if(d): return b'\x0d' + uleb(d)

DATA, N, E, OUT, X, I, J, F, ROOT = range(9)
def log(v): return v + c(512) + ADD + LOAD8                 # log[v]
def exp_of(k): return k + LOAD8                              # exp[k]
def mul(a, b):                                               # a*b in GF(256); a, b are code that push a byte
    return exp_of(log(a) + log(b) + ADD) + c(0) + a + c(0) + NE + b + c(0) + NE + AND + SELECT
def loop_up(i, start, end, body):                            # for i = start; i < end; i++
    return start + set_(i) + BLOCK + LOOP + get(i) + end + GE_S + br_if(1) + body + get(i) + c(1) + ADD + set_(i) + br(0) + END + END

code = b''
# tables
code += c(1) + set_(X)
code += loop_up(I, c(0), c(255), (
    get(I) + get(X) + STORE8 +
    c(512) + get(X) + ADD + get(I) + STORE8 +
    get(X) + c(1) + SHL + set_(X) +
    get(X) + c(256) + AND + IF + get(X) + c(0x11d) + XOR + set_(X) + END))
code += loop_up(I, c(0), c(255), get(I) + c(255) + ADD + get(I) + LOAD8 + STORE8)
# generator polynomial, highest power first, g[0] = 1
code += c(1024) + c(1) + STORE8
code += loop_up(J, c(1), get(E) + c(1) + ADD, c(1024) + get(J) + ADD + c(0) + STORE8)
code += c(1) + set_(ROOT)
def gen_step():
    g = lambda j, off=0: get(j) + c(1024 + off) + ADD            # address of g[j + off]
    body = g(J) + g(J) + LOAD8 + mul(g(J, -1) + LOAD8, get(ROOT)) + XOR + STORE8
    # j runs from i+1 down to 1
    return get(I) + c(1) + ADD + set_(J) + BLOCK + LOOP + get(J) + c(1) + LT_S + br_if(1) + body + get(J) + c(1) + SUB + set_(J) + br(0) + END + END
code += loop_up(I, c(0), get(E), gen_step() + get(ROOT) + log(get(ROOT)) + c(1) + ADD + LOAD8 + set_(ROOT))
# remainder of data * x^e divided by the generator
code += loop_up(I, c(0), get(E), get(OUT) + get(I) + ADD + c(0) + STORE8)
def division():
    out = lambda j, off=0: get(OUT) + get(j) + ADD + c(off) + ADD
    f = get(DATA) + get(I) + ADD + LOAD8 + get(OUT) + LOAD8 + XOR + set_(F)
    shift = loop_up(J, c(0), get(E) + c(-1) + ADD, out(J) + out(J, 1) + LOAD8 + STORE8)
    last = get(OUT) + get(E) + ADD + c(-1) + ADD + c(0) + STORE8
    mix = loop_up(J, c(0), get(E), out(J) + out(J) + LOAD8 + mul(get(F), get(J) + c(1025) + ADD + LOAD8) + XOR + STORE8)
    return f + shift + last + mix
code += loop_up(I, c(0), get(N), division())

def section(i, payload): return bytes([i]) + uleb(len(payload)) + payload
def vec(items): return uleb(len(items)) + b''.join(items)
def name(s): return uleb(len(s)) + s.encode()
types = vec([b'\x60' + vec([b'\x7f'] * 4) + vec([])])
body = vec([uleb(1) + b'\x7f'] * 0 + [uleb(5) + b'\x7f']) if False else uleb(1) + uleb(5) + b'\x7f'   # 5 extra i32 locals (4..8)
fn = body + code + END
mod = b'\x00asm\x01\x00\x00\x00'
mod += section(1, types) + section(3, vec([uleb(0)])) + section(5, vec([b'\x01' + uleb(1) + uleb(1)]))
mod += section(7, vec([name('ecc') + b'\x00' + uleb(0), name('memory') + b'\x02' + uleb(0)]))
mod += section(10, vec([uleb(len(fn)) + fn]))
out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / 'mod' / 'wasm' / 'rs.wasm'
out.write_bytes(mod)
print(out, len(mod), 'bytes')
