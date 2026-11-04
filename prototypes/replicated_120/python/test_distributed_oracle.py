#!/usr/bin/env python3
"""Independent exact Q(phi)-quaternion oracle for 120 distributed Fibonacci lanes.
No simulator or synthesized RTL is executed here. Tests algebraic contract only.
"""
from fractions import Fraction as F
import json, random
from pathlib import Path

Z=(F(0),F(0)); ONE=(F(1),F(0)); PHI=(F(0),F(1))
def ga(x,y):return(x[0]+y[0],x[1]+y[1])
def gn(x):return(-x[0],-x[1])
def gs(x,y):return ga(x,gn(y))
def gm(x,y):return(x[0]*y[0]+x[1]*y[1],x[0]*y[1]+x[1]*y[0]+x[1]*y[1])
def div2(x):return (x[0]/2,x[1]/2)
def qa(x,y):return tuple(ga(a,b) for a,b in zip(x,y))
def qn(x):return tuple(gn(a) for a in x)
def qs(x,y):return qa(x,qn(y))
def qm(a,b):
    w,x,y,z=a; W,X,Y,V=b
    return (gs(gs(gs(gm(w,W),gm(x,X)),gm(y,Y)),gm(z,V)),
            gs(ga(ga(gm(w,X),gm(x,W)),gm(y,V)),gm(z,Y)),
            ga(gs(ga(gm(w,Y),gm(y,W)),gm(x,V)),gm(z,X)),
            ga(gs(ga(gm(w,V),gm(x,Y)),gm(y,X)),gm(z,W)))
g5=tuple(div2(x) for x in [ (F(0),F(-1)),(F(-1),F(0)),(F(1),F(-1)), Z ])
g6=tuple(div2(x) for x in [ (F(1),F(0)),(F(0),F(-1)),Z,(F(1),F(-1)) ])
def tick(q):return qm(qm(g5,q),g6)
def fib(a,b):return b,qa(a,b)
def rev(a,b):return qs(b,a),a
def sqval(q):return [list(map(str,x)) for x in q]
rng=random.Random(1202026)
seeds=[]
for i in range(120):
    make=lambda: tuple((F(rng.randint(-4,4)),F(rng.randint(-3,3))) for _ in range(4))
    seeds.append((make(),make()))
# Verify C^15=-I, C^30=I for the entire distributed state (both seeds).
fold_checks=recall_checks=0
for A,B in seeds:
    a,b=A,B
    for t in range(1,31):
        a,b=tick(a),tick(b)
        if t==15:
            assert a==qn(A) and b==qn(B)
            fold_checks+=1
        if t==30:
            assert a==A and b==B
            recall_checks+=1
# Verify F, reverse, and independent node overwrite.
lanes=seeds.copy()
lanes=[fib(a,b) for a,b in lanes]
assert all(lanes[k]==fib(*seeds[k]) for k in range(120))
lanes=[rev(a,b) for a,b in lanes]
assert lanes==seeds
# Combined F then C and 29 more C ticks across all nodes.
lanes=[tuple(tick(q) for q in fib(*pair)) for pair in lanes]
for _ in range(29): lanes=[tuple(tick(q) for q in pair) for pair in lanes]
assert lanes==[fib(*pair) for pair in seeds]
# Overwrite a single lane while all other 119 retain their values.
replacement=(tuple([(F(777),F(0)),Z,Z,Z]),tuple([(F(-123),F(0)),Z,Z,Z]))
lanes[57]=replacement
assert lanes[57]==replacement
assert all(lanes[k]==fib(*seeds[k]) for k in range(120) if k!=57)
# F and C commute across all node values.
assert all(tuple(tick(q) for q in fib(A,B)) == fib(tick(A),tick(B)) for A,B in seeds)
# Each lane's packed Fibonacci sequence can be regenerated from two seeds.
sequence_checks=0
for A,B in seeds:
    seq=[A,B]
    for t in range(6):seq.append(qa(seq[-2],seq[-1]))
    assert all(seq[t+2]==qa(seq[t],seq[t+1]) for t in range(6))
    sequence_checks+=1
results={"test":"120-node Fibonacci golden-quaternion exact algebraic oracle",
         "node_count":120,"pair_registers":240,
         "golden_field_coefficients_per_pair":16,
         "total_golden_field_coefficients":1920,
         "fold_15_pair_checks":fold_checks,"recall_30_pair_checks":recall_checks,
         "fib_forward_reverse_lanes":120,"combined_fib_tick_return_lanes":120,
         "isolated_overwrite_unchanged_lanes":119,
         "fib_geometric_commutation_lanes":120,"sequence_regeneration_lanes":sequence_checks,
         "rtl_simulation_executed":False,
         "note":"Exact mathematical oracle, not proof of bounded-width RTL, timing, resource usage, or hardware."}
print(json.dumps(results,indent=2))
Path(__file__).with_name('oracle_results.json').write_text(json.dumps(results,indent=2)+'\n')
