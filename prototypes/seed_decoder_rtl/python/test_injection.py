#!/usr/bin/env python3
"""Exact oracle for sparse injection into four 30-node golden Fibonacci strings."""
import random,sys,json
from math import comb
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parents[1]/'seed_decoder_120'))
from seed_decoder import Decoder,Edit,LOOPS,ZERO,add,scale,gmul,signed_dot,fib
rng=random.Random(20261104)
checks={'trials':0,'point_reads':0,'propagated_reads':0,'tree':0,'correlation':0,'boundary':0}
for trial in range(100):
 seeds=[(tuple(rng.randint(-4,4) for _ in range(8)),tuple(rng.randint(-4,4) for _ in range(8))) for _ in range(4)]
 offsets=[rng.randint(0,2) for _ in range(4)]
 lane=rng.randrange(4);at=rng.randrange(2,24)
 delta=tuple(rng.randint(-3,3) for _ in range(8))
 if delta==ZERO:delta=(1,0,0,0,0,0,0,0)
 base=Decoder(seeds,offsets)
 for kind in ('point','propagate'):
  d=Decoder(seeds,offsets,{lane:[Edit(at,delta,kind)]})
  oracle=[base.read(n) for n in LOOPS[lane]]
  oracle[at]=add(oracle[at],delta)
  if kind=='propagate':
   for i in range(at+1,30):oracle[i]=add(oracle[i-1],oracle[i-2])
  for i in range(30):
   assert d.read(LOOPS[lane][i])==oracle[i]
   checks['point_reads' if kind=='point' else 'propagated_reads']+=1
   for k in range(30-i):
    expected=ZERO
    for t in range(k+1):expected=add(expected,scale((-1)**(k-t)*comb(k,t),oracle[i+t]))
    assert d.tree_fast(LOOPS[lane][i],k)==expected
    checks['tree']+=1
  for z in range(6):
   a,b=rng.sample(LOOPS[lane],2)
   value,sq=d.correlate(a,b)
   assert value==signed_dot(d.read(a),d.read(b)) and sq==gmul(value,value)
   checks['correlation']+=1
  try:d.tree_fast(LOOPS[lane][29],1);raise AssertionError('wrapped boundary')
  except ValueError:checks['boundary']+=1
 checks['trials']+=1
assert fib(2)*2==fib(3) # one later observation may have ambiguous source
result={'verdict':'PASS','kind':'Python exact model; RTL not simulated','checks':checks,'failures':0}
(P/'injection_results.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
