#!/usr/bin/env python3
"""M0: canonical 120-node carrier-mapped wheel-30 prime benchmark.
Software ONLY. Fibonacci seed decoder is not used for primality.
No HDL execution, FPGA energy, clock or LUT measurements.
"""
from __future__ import annotations
import argparse,hashlib,json,math,statistics,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
WHEEL={1,7,11,13,17,19,23,29}
SMALL=(7,11,13)
KNOWN_PI={10_000:1229,100_000:9592,1_000_000:78498}

def carrier():
    nodes=[int(s,16) for s in (HERE/'carrier_node_of.hex').read_text().split()]
    assert len(nodes)==120 and sorted(nodes)==list(range(120))
    return nodes

def sieve(n):
    a=bytearray(b'\x01')*n
    if n:a[0]=0
    if n>1:a[1]=0
    for p in range(2,math.isqrt(n-1)+1):
        if a[p]:a[p*p:n:p]=b'\x00'*len(range(p*p,n,p))
    return a

def find_primes(n,nodes):
    divisors=[p for p,v in enumerate(sieve(math.isqrt(n-1)+1)) if v and p>13]
    primes=[]
    counts={'candidates':0,'native_rejected':0,'carried_rejected':0,
            'final_tested':0,'final_composites':0,'primes':0,
            'node_visits':0,'wraps':0}
    hits=[0]*120
    for base in range(0,n,120):
        counts['wraps']+=1
        for linear in range(min(120,n-base)):
            candidate=base+linear
            node=nodes[linear]
            hits[node]+=1
            counts['candidates']+=1
            counts['node_visits']+=1
            phase=linear%30
            if candidate in (2,3,5):
                primes.append(candidate)
                continue
            if candidate<2 or phase not in WHEEL:
                counts['native_rejected']+=1
                continue
            if any(candidate%p==0 and candidate!=p for p in SMALL):
                counts['carried_rejected']+=1
                continue
            counts['final_tested']+=1
            if all(candidate%p for p in divisors if p*p<=candidate):
                primes.append(candidate)
            else:
                counts['final_composites']+=1
    counts['primes']=len(primes)
    counts['visits_min_max']=[min(hits),max(hits)]
    counts['node_permutation_sha256']=hashlib.sha256(bytes(nodes)).hexdigest()
    assert counts['node_visits']==n
    return primes,counts

def run(limits,repeats):
    assert repeats>0
    nodes=carrier()
    results={'name':'M0 120-node carrier-mapped wheel-30 prime counting',
     'status':'PASS','verification':'Python exact prime lists against an independent bytearray sieve',
     'hardware_executed':False,'fibonacci_primality_executed':False,
     'metrics':'Python wall time; NO hardware candidates/joule or FPGA speed',
     'samples':[]}
    for limit in limits:
        if limit<15:raise ValueError('limit must be >=15')
        start=time.perf_counter()
        ground=[p for p,v in enumerate(sieve(limit)) if v]
        ground_s=time.perf_counter()-start
        timings=[]
        for _ in range(repeats):
            start=time.perf_counter()
            actual,counts=find_primes(limit,nodes)
            timings.append(time.perf_counter()-start)
            assert actual==ground,('primality mismatch',limit)
        if limit in KNOWN_PI:assert len(ground)==KNOWN_PI[limit]
        median=statistics.median(timings)
        results['samples'].append({'limit_exclusive':limit,
          'prime_count':len(actual),'exact_match':True,
          'reference_seconds':ground_s,
          'carrier_seconds':timings,'carrier_median_seconds':median,
          'carrier_candidates_per_sec':round(limit/median),
          'reference_candidates_per_sec':round(limit/ground_s),
          'stats':counts})
    return results

def main():
    cli=argparse.ArgumentParser()
    cli.add_argument('--limits',type=int,nargs='+',default=[10000,100000,1000000])
    cli.add_argument('--repeats',type=int,default=3)
    cli.add_argument('--output',default=str(HERE/'results.json'))
    args=cli.parse_args()
    result=run(args.limits,args.repeats)
    Path(args.output).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
