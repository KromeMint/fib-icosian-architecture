#!/usr/bin/env python3
"""Exact microstep oracle, NOT HDL simulation."""
from math import comb
from pathlib import Path
import random,json
def fib(n):
 if n<0:return (-1 if (-n)%2==0 else 1)*fib(-n)
 a,b=0,1
 for bit in bin(n)[2:]:
  c=a*(2*b-a);d=a*a+b*b
  a,b=(d,c+d) if bit=='1' else (c,d)
 return a
def h(i,j,prop):return 0 if i<j else (fib(i-j+1) if prop else int(i==j))
def serial(i,k,j,prop):
 d=[0]*30;cycles=0
 for t in range(k+1):
  value=h(i+t,j,prop);cycles+=1
  for order in range(t+1):
   old=d[order];d[order]=value
   if order<t:value-=old
   cycles+=1
 return d[k],cycles
counts={'cases':0,'microsteps':0,'tree_cells':0,'random_quaternion_trials':0}
for i in range(30):
 for k in range(30-i):
  counts['tree_cells']+=1
  for j in range(30):
   for prop in (0,1):
    v,steps=serial(i,k,j,prop)
    expected=sum((-1)**(k-t)*comb(k,t)*h(i+t,j,prop) for t in range(k+1))
    assert v==expected,(i,k,j,prop)
    counts['cases']+=1;counts['microsteps']+=steps
rng=random.Random(20261104)
for _ in range(120):
 a=[rng.randint(-3,3) for _ in range(8)]
 b=[rng.randint(-3,3) for _ in range(8)]
 delta=[rng.randint(-4,4) for _ in range(8)]
 i=rng.randrange(30);k=rng.randrange(30-i)
 j=rng.randrange(30);prop=rng.randrange(2);offset=rng.randrange(4)
 corr,_=serial(i,k,j,prop);n=offset+i-k
 direct=[fib(n-1)*a[c]+fib(n)*b[c]+corr*delta[c] for c in range(8)]
 oracle=[sum((-1)**(k-t)*comb(k,t)*(
      fib(offset+i+t-1)*a[c]+fib(offset+i+t)*b[c]+
      h(i+t,j,prop)*delta[c]) for t in range(k+1)) for c in range(8)]
 assert direct==oracle
 counts['random_quaternion_trials']+=1
result={'status':'PASS','model':'Python scalar microsteps, NOT RTL simulation',
        'checks':counts,'max_correction_microsteps':495,
        'rtl_compiled':False,'rtl_simulated':False,'synthesized':False}
Path(__file__).with_name('results.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
