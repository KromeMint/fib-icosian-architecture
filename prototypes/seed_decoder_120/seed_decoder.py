#!/usr/bin/env python3
"""Exact, on-demand Fibonacci difference-tree and movable-anchor decoder.

No HDL claims. Uses the canonical 120-node carrier ROMs. Stores 2 seeds/lane
and optional corrections; no 120-word materialized Fibonacci payload array.
"""
from __future__ import annotations
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from math import comb

BASE = Path(__file__).resolve().parents[1] / 'carrier_native_120' / 'rom'
TICK = [int(x, 16) for x in (BASE/'carrier_tick.hex').read_text().split()]
NODE_OF = [int(x, 16) for x in (BASE/'carrier_node_of.hex').read_text().split()]
assert len(TICK) == len(NODE_OF) == 120
assert sorted(NODE_OF) == list(range(120))
LOOPS = [tuple(NODE_OF[30*j:30*(j+1)]) for j in range(4)]
POSITION = {node:(lane, pos) for lane, loop in enumerate(LOOPS) for pos,node in enumerate(loop)}
assert len(POSITION) == 120
assert all(TICK[loop[i]] == loop[(i+1)%30] for loop in LOOPS for i in range(30))

ZERO = (0,)*8

def add(a,b): return tuple(x+y for x,y in zip(a,b))
def scale(n,a): return tuple(n*x for x in a)
def sub(a,b): return add(a,scale(-1,b))

@lru_cache(None)
def fib(n):
    if n < 0:
        return (-1 if (-n)%2 == 0 else 1)*fib(-n)
    a,b=0,1
    for bit in bin(n)[2:]:
        c=a*(2*b-a); d=a*a+b*b
        a,b=(d,c+d) if bit=='1' else (c,d)
    return a

def gmul(x,y):
    """(a+b phi)(c+d phi)=(ac+bd)+(ad+bc+bd)phi."""
    a,b=x;c,d=y
    return a*c+b*d,a*d+b*c+b*d

def signed_dot(q,r):
    """Golden field dot of 4 quaternion components, NOT the magnitude_cpu 5-class code."""
    a=b=0
    for k in range(0,8,2):
        c,d=gmul(q[k:k+2],r[k:k+2]);a+=c;b+=d
    return a,b

def gsquare(pair): return gmul(pair,pair)

@dataclass(frozen=True)
class Edit:
    at: int
    delta: tuple[int,...]
    kind: str # point or propagate

class Decoder:
    def __init__(self,seeds,offsets=(0,0,0,0),edits=None):
        assert len(seeds)==len(offsets)==4
        self.seeds=tuple((tuple(a),tuple(b)) for a,b in seeds)
        self.offsets=tuple(offsets)
        self.edits={k:list(v) for k,v in (edits or {}).items()}
        assert all(len(a)==len(b)==8 for a,b in self.seeds)
        for lane, lst in self.edits.items():
            assert lane in range(4)
            assert all(e.kind in ('point','propagate') and 0<=e.at<30 and len(e.delta)==8 for e in lst)

    def raw(self,lane,pos):
        assert lane in range(4) and 0<=pos<30
        a,b=self.seeds[lane];n=self.offsets[lane]+pos
        return add(scale(fib(n-1),a),scale(fib(n),b))

    def value(self,lane,pos):
        q=self.raw(lane,pos)
        for e in self.edits.get(lane,()):
            if e.kind=='point' and pos==e.at:
                q=add(q,e.delta)
            elif e.kind=='propagate' and pos>=e.at:
                q=add(q,scale(fib(pos-e.at+1),e.delta))
        return q

    def read(self,node):
        lane,pos=POSITION[node]
        return self.value(lane,pos)

    def tree(self,node,depth):
        """Forward difference Δ^depth of values starting at node's position.

        Boundary mask: depth cannot cross the 30-cell tail.
        """
        lane,pos=POSITION[node]
        if not (0<=depth<30-pos):
            raise ValueError('finite string boundary: cannot wrap cycle')
        q=ZERO
        for t in range(depth+1):
            q=add(q,scale((-1)**(depth-t)*comb(depth,t),self.value(lane,pos+t)))
        return q

    def tree_fast(self,node,depth):
        """Direct registered tree read. Unedited path is one shifted Fibonacci value.

        Sparse correction: binomial response for point edits; convolve the
        Fibonacci impulse response for propagating edits. No full tree stored.
        """
        lane,pos=POSITION[node]
        if not (0<=depth<30-pos):
            raise ValueError('finite string boundary: cannot wrap cycle')
        a,b=self.seeds[lane]
        n=self.offsets[lane]+pos-depth
        q=add(scale(fib(n-1),a),scale(fib(n),b))
        for e in self.edits.get(lane,()):
            if e.kind=='point':
                t=e.at-pos
                if 0<=t<=depth:
                    q=add(q,scale((-1)**(depth-t)*comb(depth,t),e.delta))
            else:
                coeff=sum((-1)**(depth-t)*comb(depth,t)*fib(pos+t-e.at+1)
                          for t in range(max(0,e.at-pos),depth+1))
                q=add(q,scale(coeff,e.delta))
        return q

    def correlate(self,anchor,target,depth=0):
        """Signed exact golden pair and its square from two addressed payload values."""
        p=signed_dot(self.read(anchor),self.tree(target,depth))
        return p,gsquare(p)

    def checked_read(self,node,width=32):
        q=self.read(node)
        bound=1<<(width-1)
        if any(x < -bound or x >=bound for x in q):
            raise OverflowError(f'derived value exceeds signed {width}-bit component')
        return q
