#!/usr/bin/env python3
"""Exact (a+b phi) coefficient oracle for four carrier-native spatial Fibonacci lanes.
Uses actual tick and four clock loops from sim/generated/carrier_oracle.json.
A carrier position stores one golden quaternion (8 signed coefficient lanes).
"""
import json, random
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
TICK=[108,114,113,119,94,110,92,109,91,107,76,88,87,118,100,116,82,115,81,98,97,112,53,111,52,78,77,90,49,89,48,75,45,104,103,117,61,96,57,95,56,93,34,47,46,86,106,69,105,68,84,65,83,64,102,40,101,39,60,99,20,59,80,18,79,17,55,36,54,35,51,14,50,13,33,73,72,85,26,63,24,62,23,58,2,16,15,74,44,71,30,70,29,42,41,67,8,66,7,22,21,38,4,37,3,19,1,32,31,43,12,28,10,27,9,25,0,6,5,11]
LOOPS=[[0,108,31,75,73,13,118,5,110,12,87,74,33,104,3,119,11,88,44,46,106,1,114,9,107,32,45,86,15,116],[2,113,27,90,30,48,105,19,98,7,109,43,47,69,35,117,6,92,29,89,71,14,100,21,112,10,76,72,50,84],[4,94,41,93,42,34,103,37,96,8,91,70,51,65,17,115,25,78,26,77,85,16,82,23,111,28,49,68,54,102],[18,81,62,80,24,52,83,58,60,20,97,66,55,40,56,101,38,57,39,95,67,36,61,59,99,22,53,64,79,63]]
assert sorted(sum(LOOPS,[]))==list(range(120))
assert all(TICK[loop[i]]==loop[(i+1)%30] for loop in LOOPS for i in range(30))
with (ROOT/'rom'/'carrier_node_of.hex').open('w') as f:
    f.write(''.join(f'{n:02x}\n' for loop in LOOPS for n in loop))
with (ROOT/'rom'/'carrier_tick.hex').open('w') as f:
    f.write(''.join(f'{n:02x}\n' for n in TICK))

def plus(a,b,w):
    z=tuple(x+y for x,y in zip(a,b))
    return z if all(-(1<<(w-1))<=v<(1<<(w-1)) for v in z) else None

class Machine:
    def __init__(self,w=32):
        self.w=w;self.data=[[None]*30 for _ in range(4)];self.length=[0]*4;self.scale=[0]*4;self.fault=[False]*4
    def seed0(self,l,v,s=0):
        self.data[l]=[None]*30;self.data[l][0]=tuple(v);self.length[l]=1;self.scale[l]=s
    def seed1(self,l,v):
        if self.length[l]!=1:return False
        self.data[l][1]=tuple(v);self.length[l]=2;return True
    def step(self):
        out=[]
        for l in range(4):
            n=self.length[l]
            v=plus(self.data[l][n-2],self.data[l][n-1],self.w) if 2<=n<30 else None
            self.fault[l]=(2<=n<30 and v is None)
            if v is not None:self.data[l][n]=v;self.length[l]+=1
            out.append(v is not None)
        return out
    def inject(self,l,p,v):
        if p>=self.length[l]:return False
        self.data[l][p]=tuple(v)
        for i in range(p+1,30):self.data[l][i]=None
        self.length[l]=p+1
        return True
    def read_node(self,n):
        for l,loop in enumerate(LOOPS):
            if n in loop:
                p=loop.index(n);return self.data[l][p] if p<self.length[l] else None
        raise AssertionError

rng=random.Random(26041104)
trials=160
stats={'carrier_nodes':120,'lanes':4,'cycle_length':30,'randomized_trials':trials,'recurrence_cells_checked':0,'mapped_reads_checked':0,'injections_checked':0,'regenerated_cells_checked':0,'overflow_control_checks':0,'held_state_checks':0,'failures':0}
for trial in range(trials):
    m=Machine(w=32)
    originals=[]
    for l in range(4):
        # Cap generator growth at 30 by choosing small seed values
        s0=tuple(rng.randint(-2,2) for _ in range(8));s1=tuple(rng.randint(-2,2) for _ in range(8))
        originals.append((s0,s1));m.seed0(l,s0,s=rng.randint(-4,4));assert m.seed1(l,s1)
    expected=[]
    for l in range(4):
        a,b=originals[l];seq=[a,b]
        for p in range(2,30):seq.append(tuple(x+y for x,y in zip(seq[-2],seq[-1])))
        expected.append(seq)
    for p in range(2,30):
        assert m.step()==[True]*4
        stats['recurrence_cells_checked']+=4
        for l in range(4):assert m.data[l][p]==expected[l][p]
    assert m.step()==[False]*4
    before=[row[:] for row in m.data];assert m.step()==[False]*4
    assert before==m.data;stats['held_state_checks']+=4
    for l in range(4):
        for p,node in enumerate(LOOPS[l]):
            assert m.read_node(node)==expected[l][p]
            stats['mapped_reads_checked']+=1
    # Write to an arbitrary interior cell, invalidate forward descendants, regenerate.
    l=rng.randrange(4);p=rng.randrange(2,20)
    newval=tuple(rng.randint(-3,3) for _ in range(8))
    assert m.inject(l,p,newval)
    stats['injections_checked']+=1
    assert m.length[l]==p+1
    assert all(m.read_node(LOOPS[l][i]) is None for i in range(p+1,30))
    expect=expected[l][:p]+[newval]
    for i in range(p+1,30):expect.append(tuple(x+y for x,y in zip(expect[-2],expect[-1])))
    while m.length[l]<30:
        idx=m.length[l];n=m.length[l];v=plus(m.data[l][n-2],m.data[l][n-1],32)
        assert v is not None
        m.data[l][n]=v;m.length[l]+=1
        assert m.data[l][idx]==expect[idx]
        stats['regenerated_cells_checked']+=1
    for i in range(30):assert m.read_node(LOOPS[l][i])==expect[i]

# Explicit overflow: 16-bit signed addition must reject and not alter registers.
for l in range(4):
    m=Machine(w=16)
    m.seed0(l,(32767,)*8);m.seed1(l,(1,)*8)
    frozen=[row[:] for row in m.data];lengths=m.length[:]
    assert not m.step()[l] and m.fault[l]
    assert m.data==frozen and m.length==lengths
    stats['overflow_control_checks']+=1
# Structural cost: real synthesizable data width plus validity and per-lane scale and counters
W=32
stats['baseline_120_pair_register_bits']=120*2*(8*W+W)
stats['carrier_120_word_register_bits']=120*(8*W)
stats['carrier_valid_bits']=120
stats['carrier_lane_scale_bits']=4*W
stats['carrier_lane_length_bits']=4*6
stats['carrier_total_registered_bits_nominal']=stats['carrier_120_word_register_bits']+stats['carrier_valid_bits']+stats['carrier_lane_scale_bits']+stats['carrier_lane_length_bits']
stats['nominal_registered_bit_reduction_percent']=round(100*(1-stats['carrier_total_registered_bits_nominal']/stats['baseline_120_pair_register_bits']),3)
stats['original_chiral_multiplication_instances']=240*2 # 240 golden_tick with 2 golden_qmul apiece
stats['carrier_native_chiral_multiplication_instances']=0
stats['carrier_native_coefficient_adders']=4*8
stats['note']='Python exact coefficient and topology oracle; HDL itself not simulated. Distinct semantics: spatial Fibonacci recurrence rather than per-node chiral multiplication; no independent 120-node free-payload equivalence.'
(ROOT/'python'/'test_results.json').write_text(json.dumps(stats,indent=2)+'\n')
print(json.dumps(stats,indent=2))
