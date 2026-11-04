from pathlib import Path
#!/usr/bin/env python3
"""Independent exact golden-pair model of golden_tick and injected memory.
Sources: rtl/golden_tick.sv, rtl/golden_qmul.sv, compiler/string_carrier_bridge.py.
This is a MODEL test, not a gate-level/RTL simulator or silicon measurement.
"""
from fractions import Fraction as F
from random import Random
import json
import sympy as S

# a+b*phi, phi^2=phi+1. Exact rational coefficients.
def G(a=0,b=0): return (F(a),F(b))
def add(a,b):return (a[0]+b[0],a[1]+b[1])
def sub(a,b):return (a[0]-b[0],a[1]-b[1])
def neg(a):return (-a[0],-a[1])
def mul(a,b):return (a[0]*b[0]+a[1]*b[1],a[0]*b[1]+a[1]*b[0]+a[1]*b[1])
def div2(a):return (a[0]/2,a[1]/2)
def Q(*args):return tuple(args)
def qadd(a,b):return tuple(add(x,y) for x,y in zip(a,b))
def qsub(a,b):return tuple(sub(x,y) for x,y in zip(a,b))
def qneg(a):return tuple(neg(x) for x in a)
def qmul(a,b):
    w,x,y,z=a; W,X,Y,Z=b
    return Q(sub(sub(sub(mul(w,W),mul(x,X)),mul(y,Y)),mul(z,Z)),
             sub(add(add(mul(w,X),mul(x,W)),mul(y,Z)),mul(z,Y)),
             add(sub(add(mul(w,Y),mul(y,W)),mul(x,Z)),mul(z,X)),
             add(sub(add(mul(w,Z),mul(x,Y)),mul(y,X)),mul(z,W)))
zero=G(); unit=G(1); zq=Q(zero,zero,zero,zero)
# from rtl/golden_tick.sv: g5,g6 numerators, scale 2^-1.
g5=Q(div2(G(0,-1)),div2(G(-1)),div2(G(1,-1)),zero)
g6=Q(div2(G(1)),div2(G(0,-1)),zero,div2(G(1,-1)))
def tick(q):return qmul(qmul(g5,q),g6)
def qpowtick(q,k):
    for _ in range(k):q=tick(q)
    return q
def fmtg(a):return [str(a[0]),str(a[1])]
def fmtq(q):return [fmtg(x) for x in q]
def sg(a):return S.Rational(a[0].numerator,a[0].denominator)+S.Rational(a[1].numerator,a[1].denominator)*(1+S.sqrt(5))/2

def serial_lineage(a,r=G(0,1)):
    return [sub(a[i+1],mul(r,a[i])) for i in range(len(a)-1)]

def test():
    rng=Random(20261104)
    # 4-observation operator for the SIGNED real-component readout.
    bases=[Q(*[unit if i==j else zero for i in range(4)]) for j in range(4)]
    O=S.Matrix([[sg(qpowtick(b,k)[0]) for b in bases] for k in range(4)])
    det=S.simplify(O.det()); assert det!=0
    Oinv=O.inv()
    checks={'payload_trials':0,'arithmetic_nontrivial':0,'fold15':0,'recall30':0,'reconstruction':0,'exact_string_syndrome':0,'observed_zero_preinjection':0,'persist_30_after_injection':0}
    failures=[]
    sample={}
    for trial in range(120):
        def randq():return Q(*[G(rng.randrange(-4,5),rng.randrange(-4,5)) for _ in range(4)])
        base=randq(); delta=randq()
        if delta==zq:delta=Q(G(2,-1),G(1,1),G(0,-1),G(3,-2))
        tau=rng.randrange(2,27)
        # The arithmetic and memory operate on the SAME q register.
        folded=qpowtick(base,15); recalled=qpowtick(base,30)
        if folded==qneg(base):checks['fold15']+=1
        else:failures.append((trial,'fold'))
        if recalled==base:checks['recall30']+=1
        else:failures.append((trial,'recall'))
        if tick(base)!=base:checks['arithmetic_nontrivial']+=1
        # Store current state and inject delta, then propagate both reference and payload.
        ref=base; live=base
        ys=[]; full=[]
        for t in range(tau+34):
            if t==tau: live=qadd(live,delta)  # a writable injection, not a new independent clock loop
            d=qsub(live,ref)
            ys.append(d[0]);full.append(d)
            ref=tick(ref);live=tick(live)
        if all(ys[t]==zero for t in range(tau)):checks['observed_zero_preinjection']+=1
        # Four signed observations after first injection tick.
        obs=[sg(ys[tau+k]) for k in range(4)]
        recovered=Oinv*S.Matrix(obs)
        true=S.Matrix([sg(v) for v in delta])
        if all(S.simplify(recovered[i]-true[i])==0 for i in range(4)):checks['reconstruction']+=1
        else:failures.append((trial,'reconstruction'))
        # Last nonreference state after exactly 30 ticks from injection.
        if full[tau+30]==delta:checks['persist_30_after_injection']+=1
        else:failures.append((trial,'30-tick injection memory'))
        # String syndrome detects a localized perturbation to a phi-recursive sequence.
        a=[G(1)];phi=G(0,1)
        for _ in range(7):a.append(mul(a[-1],phi))
        modified=a.copy(); modified[3]=add(modified[3],delta[0])
        synd=serial_lineage(modified)
        target=[zero]*7
        target[2]=delta[0];target[3]=neg(mul(phi,delta[0]))
        if synd==target:checks['exact_string_syndrome']+=1
        else:failures.append((trial,'string syndrome'))
        checks['payload_trials']+=1
        if trial==0:
            sample={'injection_tick':tau,'initial_payload':fmtq(base),'injected_delta':fmtq(delta),
                    'first_four_signed_reference_residuals':[fmtg(x) for x in ys[tau:tau+4]],
                    'reconstructed_delta':[str(S.simplify(x)) for x in recovered],
                    'full_state_at_injection_plus_30':fmtq(full[tau+30])}
    # The first three signed projections cannot determine four generic unknowns.
    rank3=O[:3,:].rank();rank4=O.rank()
    # Structural indistinguishability of q vs -q under squared real projection.
    example=Q(G(2,-1),G(1,2),G(-3,1),G(0,-2))
    mag_blind=all(S.simplify(sg(qpowtick(example,k)[0])**2-sg(qpowtick(qneg(example),k)[0])**2)==0 for k in range(30))
    result={'type':'independent exact software model, NOT RTL/silicon','arithmetic':'Q(phi) exact rational golden coefficients, repo g5/g6',
            'counts':checks,'failures':failures,'four_tick_observability_determinant':str(det),
            'rank_3':rank3,'rank_4':rank4,'squared_readout_sign_blind':mag_blind,
            'sample':sample,'notes':[
                'Signed payload readout is a proposed instrument: magnitude_cpu currently compares fixed geometry, not dynamic payload.',
                'No RTL simulator installed; this test does not demonstrate synthesized timing, area, power or chip-level co-resident integration.',
                'A full, known signed reference and known injection start are used for reconstruction; unannounced injection-time ambiguity is not addressed.',
                'The golden data uses unbounded rational coefficients; fixed RTL word-width overflow must be tested separately.',
                '30-tick return is recovery of a derived state, not 30 independently writable history frames.'
            ]}
    assert not failures and all(checks[k]==120 for k in ('fold15','recall30','reconstruction','exact_string_syndrome','observed_zero_preinjection','persist_30_after_injection'))
    assert rank3==3 and rank4==4 and mag_blind
    return result
if __name__=='__main__':
    result=test()
    p=str(Path(__file__).resolve().parents[1]/'results/icosian_compute_memory_joint_results.json')
    with open(p,'w') as f:json.dump(result,f,indent=2)
    print(json.dumps(result,indent=2))
