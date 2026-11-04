"""Prototype-level IAM golden/Fibonacci movable-reference benchmark.

Uses exact Q(phi) arithmetic and the g5,g6 RTL constants from the companion
existing test module. No RTL is instantiated or synthesized.
Run: python experiments/iam_hybrid_fib_benchmark.py
"""
from __future__ import annotations
from pathlib import Path
from random import Random
from collections import Counter
import json, sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from golden_fib_coordinate_test import (
 G,Z,ONE,PHI,I,J,K,L,BASIS,SCHEDULES,tick,evolve,qadd,qneg,qscale,
 qdot,rank,invert,observer_matrix,observation,matvec,
 fibonacci,sample_quaternion
)

NTRIALS=24
LENGTH=6
rng=Random(20261104)
ZERO=(Z,Z,Z,Z)


def phi_rec(seq):
    return tuple(qadd(seq[n+1],qneg(qscale(seq[n],PHI))) for n in range(len(seq)-1))

def fib_res(seq):
    return tuple(qadd(seq[n+2],qneg(qadd(seq[n+1],seq[n]))) for n in range(len(seq)-2))

def observable(schedule,q):
    return observation(schedule,q)


def q_at_time_after_inject(base,delta,t_inj,t):
    # injected AFTER transport has reached t_inj, then transported t-t_inj steps
    return qadd(evolve(base,t),evolve(delta,t-t_inj)) if t>=t_inj else evolve(base,t)


def all_tests():
    results={"model":"exact Q(phi) golden quaternion arithmetic; generator constants from rtl/golden_tick.sv", "trials":NTRIALS,"words_per_fib_string":LENGTH,
             "not_measured":"FPGA LUT/FF area, timing, power and new RTL functionality"}
    for name, schedule in SCHEDULES.items():
        A=observer_matrix(schedule)
        assert rank(A)==4,name
        inv=invert(A)
        count=Counter()
        for case in range(NTRIALS):
            seed0=sample_quaternion(rng);seed1=sample_quaternion(rng)
            words=fibonacci(seed0,seed1,LENGTH)
            # engine computes on all words, retaining their state through the period
            evolved=[evolve(q,7) for q in words]
            assert evolved==fibonacci(evolve(seed0,7),evolve(seed1,7),LENGTH)
            if all(evolved[i]==words[i] for i in range(LENGTH)):count['unchanged_after_compute']+=1
            if any(evolve(q,30)!=q for q in words):count['failed_30_tick_recall']+=1
            if any(evolve(q,15)!=qneg(q) for q in words):count['failed_15_tick_fold']+=1
            # decode the two seeds from only scalar projections; grow whole string
            decode=lambda q:matvec(inv,observable(schedule,q))
            recovered=fibonacci(decode(seed0),decode(seed1),LENGTH)
            if recovered!=words:count['failed_seed_string_recovery']+=1
            if any(r!=ZERO for r in fib_res(words)):count['failed_fib_constraint']+=1
            # one injected fault after state evolution, determine changed word from known seed recurrence
            corrupted=list(words); idx=2+case%(LENGTH-2)
            delta=sample_quaternion(rng)
            if delta==ZERO:delta=(ONE,Z,Z,Z)
            corrupted[idx]=qadd(corrupted[idx],delta)
            bad=[i for i,(x,y) in enumerate(zip(corrupted,words)) if x!=y]
            if bad!=[idx]:count['fault_location_failure']+=1
            if qadd(corrupted[idx],qneg(recovered[idx]))!=delta:count['fault_value_failure']+=1
            # Does the recurrence flag an alteration when no clean reference is supplied?
            if all(r==ZERO for r in fib_res(corrupted)):count['silent_corruption']+=1
        results[name]={"scalar_observations_per_independent_quaternion":4,
             "observable_rank":4,"distinct_temporal_ticks":len(set(t for _,t in schedule)),
             "parallel_anchor_ports_needed_for_stated_latency":max(sum(1 for _,tt in schedule if tt==t) for t in set(t for _,t in schedule)),
             "minimum_time_slots_if_enough_ports":len(set(t for _,t in schedule)),
             "read_accesses_if_one_observation_port":len(schedule),
             "golden_field_components_independent_for_fib_string":8,
             "golden_field_components_unconstrained":4*LENGTH,
             "seed_observations_for_string":8,
             "unconstrained_observations_for_string":4*LENGTH,
             "failures":{k:count[k] for k in ("unchanged_after_compute","failed_30_tick_recall","failed_15_tick_fold","failed_seed_string_recovery","failed_fib_constraint","fault_location_failure","fault_value_failure","silent_corruption")},"successful_trials":NTRIALS if not any(count.values()) else None,"passes":all(v==0 for v in count.values())}
    # Independent check: a Q(phi) Fibonacci recurrence commutes with linear golden tick.
    commute_fail=0
    for _ in range(NTRIALS):
        a=sample_quaternion(rng);b=sample_quaternion(rng)
        seq=fibonacci(a,b,LENGTH)
        if [tick(q) for q in seq]!=fibonacci(tick(a),tick(b),LENGTH):commute_fail+=1
    results['fib_tick_commutation']={'failures':commute_fail,'trials':NTRIALS}
    # Discriminate phi-tuned family from arbitrary payloads; show exact residual cancellation.
    phifail=0; faultfail=0
    for _ in range(NTRIALS):
        seed=sample_quaternion(rng);seq=[seed]
        for i in range(6):seq.append(qscale(seq[-1],PHI))
        if any(r!=ZERO for r in phi_rec(seq)):phifail+=1
        altered=list(seq);altered[3]=qadd(altered[3],(ONE,Z,Z,Z))
        if all(r==ZERO for r in phi_rec(altered)):faultfail+=1
    results['phi_tuned_relation']={'clean_residual_failures':phifail,'injected_faults_undetected':faultfail}
    # Negative control: no recurrence assumption means reconstruction of unseen words is invalid.
    false_reconstruction=0
    for _ in range(NTRIALS):
        independent=[sample_quaternion(rng) for i in range(LENGTH)]
        if fibonacci(independent[0],independent[1],LENGTH)!=independent:false_reconstruction+=1
    results['negative_control']={'unconstrained_strings_not_reconstructible_from_2_seeds':false_reconstruction,'trials':NTRIALS}
    # Golden scaling is separate from unit quaternion transport and must be tracked explicitly.
    results['interpretation']={
      'seed_vs_unconstrained_representation_reduction':1-8/(4*LENGTH),
      'one_port_read_accesses_all_schedules':4,
      'does_not_demonstrate_speedup':True,
      'stored_independent_entropy_not_amplified':True,
      'literal_memory_storage':'Software arrays retain both independent seed quaternions; generated words are derived, not additional independent writable storage',
      'known_recurrence_assumed':True,
      'known_injection_epoch_not_tested_here':True,
      'new_hardware_rtl_co_resident_tested':False
    }
    assert all(results[k]['passes'] for k in SCHEDULES)
    assert commute_fail==phifail==faultfail==0
    assert false_reconstruction==NTRIALS
    return results

if __name__=='__main__':
    result=all_tests()
    output=str(Path(__file__).resolve().parents[1]/'results/iam_hybrid_fib_benchmark_results.json')
    with open(output,'w') as f:json.dump(result,f,indent=2)
    print(json.dumps(result,indent=2))
