#!/usr/bin/env python3
"""Exact golden-quaternion impulse recovery experiment.

Source operator: KromeMint/icosian-lattice-computer rtl/golden_tick.sv
  G5 = ((0,-1),(-1,0),(1,-1),(0,0))/2
  G6 = ((1,0),(0,-1),(0,0),(1,-1))/2
A scalar signed real-component observer is a proposed augmentation, NOT
presently wired to injected golden payload in magnitude_cpu.sv or memory_top.sv.
"""
from __future__ import annotations
from pathlib import Path
import json, random
from collections import Counter
import sympy as s

phi=(1+s.sqrt(5))/2
K=s.QQ.alg_field(s.sqrt(5)) if False else None

def simp(x): return s.simplify(s.expand(x))

def mul(a,b):
    w,x,y,z=a; W,X,Y,Z=b
    return [simp(w*W-x*X-y*Y-z*Z),simp(w*X+x*W+y*Z-z*Y),
            simp(w*Y-x*Z+y*W+z*X),simp(w*Z+x*Y-y*X+z*W)]

g5=[-phi/2,-s.Rational(1,2),(1-phi)/2,s.Integer(0)]
g6=[s.Rational(1,2),-phi/2,s.Integer(0),(1-phi)/2]
C=s.Matrix.hstack(*[s.Matrix(mul(mul(g5,[int(i==j) for i in range(4)]),g6)) for j in range(4)])
C=C.applyfunc(simp)
I=s.eye(4)
assert (C**15+I).applyfunc(simp)==s.zeros(4)
assert (C**30-I).applyfunc(simp)==s.zeros(4)
T=36
CP=[I]
for k in range(T+1): CP.append((CP[-1]*C).applyfunc(simp))
m=s.Matrix([[1,0,0,0]])
O=s.Matrix.vstack(*[(m*CP[k]) for k in range(4)]).applyfunc(simp)
det=simp(O.det()); assert det!=0
Oinv=O.inv().applyfunc(simp)
# The inverse maps four successive scalar readings to the four-component state.
# A different reference (or magnitude-only readout) changes identifiability.

def measure(eta,tau,nticks=T):
    return [s.Integer(0) if t<tau else simp((m*CP[t-tau]*eta)[0]) for t in range(nticks)]

def recover(y,nticks=T):
    results=[]
    for tau in range(nticks-3):
        if any(v!=0 for v in y[:tau]): continue
        eta=(Oinv*s.Matrix(y[tau:tau+4])).applyfunc(simp)
        if eta==s.zeros(4,1): continue
        if all(simp((m*CP[t-tau]*eta)[0]-y[t])==0 for t in range(tau,nticks)):
            results.append((tau,tuple(eta)))
    return results

rng=random.Random(20261104)
def random_eta():
    while True:
        a=[rng.randint(-2,2) for i in range(8)]
        x=s.Matrix([simp(a[2*i]+a[2*i+1]*phi) for i in range(4)])
        if any(v!=0 for v in x):return x

sample_eta=s.Matrix([2-phi,1+phi,-phi,3-2*phi])
sample_tau=9
outcome=recover(measure(sample_eta,sample_tau))
assert (sample_tau,tuple(sample_eta)) in outcome

stats=Counter();ambiguous=[];bad=[]
for i in range(60):
    tau=rng.randrange(4,27)
    eta=random_eta()
    ans=recover(measure(eta,tau))
    original=(tau,tuple(eta))
    if original not in ans:bad.append((i,'true case missed'))
    stats[len(ans)]+=1
    if len(ans)!=1:ambiguous.append({'trial':i,'actual_tau':tau,'candidates':len(ans),'times':[a for a,b in ans]})

# Adversarial injection: real component initially zero; true injection tick becomes invisible.
# Find explicit example for which an earlier candidate reproduces all scalar observations.
adversarial=None
for eta in [s.Matrix([0,1,0,0]),s.Matrix([0,0,1,0]),s.Matrix([0,0,0,1])]:
    tau=12
    ans=recover(measure(eta,tau))
    if len(ans)>1:
        adversarial={'true_tau':tau,'true_eta':[str(x) for x in eta],
                     'times':[t for t,x in ans],
                     'candidate_eta':[[str(v) for v in e] for t,e in ans]}
        break

# Two impulses share the same linear observation: find alternative two-injection explanations
# without additional assumptions (not asserting actual model can uniquely separate two).
tau1,tau2=8,15
eta1,eta2=s.Matrix([1,0,1,0]),s.Matrix([0,1,0,1])
y1=measure(eta1,tau1);y2=measure(eta2,tau2)
ys=[simp(a+b) for a,b in zip(y1,y2)]
ones=recover(ys)

result={
'operator_source':'rtl/golden_tick.sv from KromeMint/icosian-lattice-computer',
'observer':'signed real golden coefficient / signed quaternion projection (proposed external sensor)',
'det_observability':str(det),
'rank_first_three':s.Matrix.vstack(*[(m*CP[k]) for k in range(3)]).rank(),
'fold15':True,'period30':True,
'sample':{'injection_time':sample_tau,'true_eta':[str(x) for x in sample_eta],
          'candidate_times':[tau for tau,e in outcome],
          'recovery_exact':(sample_tau,tuple(sample_eta)) in outcome},
'random_trials':60,'number_of_candidate_times_histogram':dict(stats),
'missed_true':bad,'ambiguous_first_examples':ambiguous[:5],
'adversarial_zero_initial_readout':adversarial,
'double_injection':{'injection_times':[tau1,tau2],
                    'single_injection_candidates':len(ones),
                    'note':'single impulse model intentionally misspecified for two injected impulses'},
'caveat':'Mathematical model only: magnitude_cpu.sv compares fixed carrier coordinates, not payload; RTL not modified or verified on FPGA.'
}
print(json.dumps(result,indent=2))
with open(str(Path(__file__).resolve().parents[1]/'results/golden_unknown_injection_recovery_results.json'),'w') as f:json.dump(result,f,indent=2)
