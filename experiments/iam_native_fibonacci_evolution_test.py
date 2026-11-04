"""Native Fibonacci state-evolution test on exact Q(phi) quaternions.
Generators are mirrored from KromeMint/icosian-lattice-computer/rtl/golden_tick.sv.
This is an exact software model, NOT RTL synthesis or KV260 verification.
Run: python experiments/iam_native_fibonacci_evolution_test.py
"""
from __future__ import annotations
from pathlib import Path
import json, sys
from random import Random
sys.path.insert(0, str(Path(__file__).resolve().parent))
from golden_fib_coordinate_test import (G,Z,ONE,PHI,qadd,qneg,qscale,tick,evolve,sample_quaternion)

ZERO=(Z,)*4

def fib_state_step(state):
    a,b=state
    return b,qadd(a,b)

def fib_state_inverse(state):
    a,b=state
    return qadd(b,qneg(a)),a

def geometric_step(state):
    return tick(state[0]),tick(state[1])

def phi_step(state):
    return qscale(state,PHI)

def fibonacci_sequence(a,b,length):
    result=[a,b]
    for _ in range(length-2):result.append(qadd(result[-2],result[-1]))
    return result

def coeff_split(q):
    return tuple(G(c.a) for c in q),tuple(G(c.b) for c in q)

rng=Random(20261104)
trials=100
length=16
results={'model':'Exact Q(phi) software model with rtl/golden_tick.sv constants',
         'tests':{},'limitations':[]}
counts={k:0 for k in ['fibonacci_two_quaternion_native_step','native_step_invertibility','commutes_with_geometric_tick','geometric_fold_and_recall','phi_eigenmode','interleaved_native_transport','string_residual_detects_fault','single_quaternion_packed_integer_fib']}
for _ in range(trials):
    a,b=sample_quaternion(rng),sample_quaternion(rng)
    state=(a,b)
    direct=fibonacci_sequence(a,b,length+1)
    cur=state
    for n in range(length):
        assert cur[0]==direct[n] and cur[1]==direct[n+1]
        nxt=fib_state_step(cur)
        assert fib_state_inverse(nxt)==cur
        cur=nxt
    counts['fibonacci_two_quaternion_native_step']+=1
    counts['native_step_invertibility']+=1
    assert fib_state_step(geometric_step(state))==geometric_step(fib_state_step(state))
    counts['commutes_with_geometric_tick']+=1
    assert (evolve(a,15),evolve(b,15))==(qneg(a),qneg(b))
    assert (evolve(a,30),evolve(b,30))==state
    counts['geometric_fold_and_recall']+=1
    q=sample_quaternion(rng)
    assert phi_step(tick(q))==tick(phi_step(q))
    assert phi_step(q)==qadd(qscale(q, G(0,1)), ZERO)
    counts['phi_eigenmode']+=1
    # Execute concurrent geometric transport and Fibonacci evolution on the SAME two state words.
    cur=state
    for n in range(10):
        cur=geometric_step(fib_state_step(cur))
        assert cur==(evolve(direct[n+1],n+1),evolve(direct[n+2],n+1))
    for n in range(10):
        # The order-30 geometric inverse is C^29.
        cur=fib_state_inverse((evolve(cur[0],29),evolve(cur[1],29)))
    assert cur==state
    counts['interleaved_native_transport']+=1
    seq=fibonacci_sequence(a,b,12)
    damaged=seq[:]
    idx=rng.randrange(2,10)
    delta=sample_quaternion(rng)
    if delta==ZERO:delta=(ONE,Z,Z,Z)
    damaged[idx]=qadd(damaged[idx],delta)
    residual=lambda x,y,z:qadd(z,qneg(qadd(x,y)))
    assert all(residual(*seq[j:j+3])==ZERO for j in range(10))
    assert any(residual(*damaged[j:j+3])!=ZERO for j in range(10))
    counts['string_residual_detects_fault']+=1
    # Rational/integer component seed pair can be packed as a+b*phi into ONE quaternion.
    aa=tuple(G(int(x.a)) for x in a)
    bb=tuple(G(int(x.a)) for x in b)
    packed=qadd(aa,qscale(bb,PHI))
    cur=packed
    x,y=aa,bb
    for n in range(12):
        assert coeff_split(cur)==(x,y)
        cur=phi_step(cur)
        x,y=y,qadd(x,y)
    counts['single_quaternion_packed_integer_fib']+=1

# A 30-period tick cannot itself implement unbounded Fibonacci evolution.
a=(ONE,Z,Z,Z);b=ZERO
s=(a,b)
for k in range(30):s=fib_state_step(s)
assert s!=(a,b)
assert evolve(a,30)==a
# Phi scalar eigenmode is not C-periodic.
q=(ONE,Z,Z,Z)
v=q
for k in range(30):v=phi_step(v)
assert v!=q
results['tests']={k:{'passes':v,'trials':trials} for k,v in counts.items()}
results['tests']['30_period_tick_alone_cannot_generate_unbounded_fibonacci']={'passes':True}
results['resource_accounting']={
 'general_golden_quaternion_fib_state':'Two independent golden quaternion states (16 Z[phi] scalar coefficients total); no new independent storage created',
 'restricted_integer_seed_pair':'One golden quaternion stores a pair of integer-coefficient quaternions as a+b*phi; arithmetic is reversible without coefficient overflow',
 'phi_eigenmode':'One golden quaternion evolves by phi multiplication; only one constrained Fibonacci family rather than arbitrary two-seed family',
 'cost':'Coefficient move + golden add for Fibonacci step; arithmetic C uses existing golden quaternion tick; no FF or timing measured'}
results['limitations']=['No RTL or silicon test performed','Unbounded Fibonacci values exceed fixed-width storage eventually; must track overflow or select modular/scale semantics','Commuting operators mathematically do not imply both perform in one free physical cycle','Reference-magnitude alone does not reveal general arbitrary golden quaternion payloads']
assert all(v['passes']==trials for v in results['tests'].values() if 'trials' in v)
out=str(Path(__file__).resolve().parents[1]/'results/iam_native_fibonacci_evolution_results.json')
with open(out,'w') as f:json.dump(results,f,indent=2)
print(json.dumps(results,indent=2))
