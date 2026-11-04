"""Independent Python behavioral check of the new RTL Fibonacci register algorithm.
Uses exact Fraction coefficients; DOES NOT execute SystemVerilog.
"""
import json, random
from fractions import Fraction
from pathlib import Path

W=32
MIN=-(1<<(W-1)); MAX=(1<<(W-1))-1

def model_step(A,sa,B,sb,rev=False):
    target=max(sa,sb)
    da,db=target-sa,target-sb
    if da>=W or db>=W:
        return None
    aa=[x<<da for x in A]
    bb=[x<<db for x in B]
    rr=[y-x if rev else x+y for x,y in zip(aa,bb)]
    if any(not(MIN<=x<=MAX) for x in aa+bb+rr):return None
    return ((tuple(rr),target,tuple(A),sa) if rev else (tuple(B),sb,tuple(rr),target))

def exact_state(A,s):return tuple(Fraction(x,2**s) for x in A)

rng=random.Random(26041104)
counts=dict(forward=0,reverse=0,overflow=0,unequal_scales=0,recurrence=0)
for _ in range(2000):
    A=tuple(rng.randrange(-10000,10001) for _ in range(8))
    B=tuple(rng.randrange(-10000,10001) for _ in range(8))
    sa=rng.randint(0,7);sb=rng.randint(0,7)
    z=model_step(A,sa,B,sb)
    assert z is not None
    A2,sa2,B2,sb2=z
    assert exact_state(A2,sa2)==exact_state(B,sb)
    assert exact_state(B2,sb2)==tuple(x+y for x,y in zip(exact_state(A,sa),exact_state(B,sb)))
    counts['forward']+=1
    if sa!=sb:counts['unequal_scales']+=1
    restore=model_step(A2,sa2,B2,sb2,rev=True)
    assert restore is not None
    A3,sa3,B3,sb3=restore
    assert exact_state(A3,sa3)==exact_state(A,sa)
    assert exact_state(B3,sb3)==exact_state(B,sb)
    counts['reverse']+=1

for k in range(16):
    A=tuple([2**31-1]+[0]*7)
    B=tuple([k+1]+[0]*7)
    assert model_step(A,0,B,0) is None
    counts['overflow']+=1

# Cross-reference the mathematical compatibility of Fibonacci with actual
# golden_tick generator constants as encoded in the existing exact model.
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'experiments'))
from golden_fib_coordinate_test import (sample_quaternion,tick,qadd)
for _ in range(200):
    a,b=sample_quaternion(rng),sample_quaternion(rng)
    assert (tick(b),tick(qadd(a,b)))==(tick(b),qadd(tick(a),tick(b)))
    counts['recurrence']+=1

out={'status':'PASS','scope':'Python behavioral model ONLY; HDL NOT run', 'width':W,'checks':counts,'notes':[
 'Fixed-width 32-bit signed golden coefficient pairs with explicit dyadic exponent',
 'Unsupported result is rejected rather than silently wrapped',
 'Full RTL simulation, synthesis, resource costs and silicon unverified']}
Path(__file__).with_name('rtl_transition_model_results.json').write_text(json.dumps(out,indent=2))
print(json.dumps(out,indent=2))
