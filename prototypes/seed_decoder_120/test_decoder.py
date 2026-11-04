#!/usr/bin/env python3
import json,random,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from seed_decoder import *

rng=random.Random(4262026)
N=80
counter=dict(tree=0,node_read=0,anchor=0,point=0,propagate=0,boundary=0,overflow=0,sign=0)
max_abs=0
for test in range(N):
    seeds=[];offsets=[]
    for lane in range(4):
        a=tuple(rng.randint(-3,3) for _ in range(8));b=tuple(rng.randint(-3,3) for _ in range(8))
        seeds.append((a,b));offsets.append(rng.randint(0,3))
    d=Decoder(seeds,offsets)
    for lane in range(4):
        v=[d.value(lane,i) for i in range(30)] # independently materialized oracle, not decoder storage
        tree=[v]
        while len(tree[-1])>1:
            row=tree[-1];tree.append([sub(row[i+1],row[i]) for i in range(len(row)-1)])
        for k,row in enumerate(tree):
            for i,expect in enumerate(row):
                assert d.tree(LOOPS[lane][i],k)==expect
                assert d.tree_fast(LOOPS[lane][i],k)==expect
                counter['tree']+=1
        for i in range(30):
            assert d.read(LOOPS[lane][i])==v[i]
            counter['node_read']+=1
        try: d.tree(LOOPS[lane][29],1);raise AssertionError('accepted wrap')
        except ValueError:counter['boundary']+=1
        j=rng.randint(3,23)
        delta=tuple(rng.randint(-2,2) for _ in range(8))
        if delta==ZERO:delta=(1,0,0,0,0,0,0,0)
        for kind in ('point','propagate'):
            ed=Decoder(seeds,offsets,{lane:[Edit(j,delta,kind)]})
            oracle=v.copy()
            if kind=='point':oracle[j]=add(oracle[j],delta)
            else:
                oracle[j]=add(oracle[j],delta)
                for i in range(j+1,30):oracle[i]=add(oracle[i-1],oracle[i-2])
            assert [ed.read(node) for node in LOOPS[lane]]==oracle
            for _ in range(5):
                k=rng.randint(0,4);i=rng.randint(0,29-k)
                expect=ZERO
                for t in range(k+1):expect=add(expect,scale((-1)**(k-t)*comb(k,t),oracle[i+t]))
                assert ed.tree(LOOPS[lane][i],k)==expect
                assert ed.tree_fast(LOOPS[lane][i],k)==expect
            counter[kind]+=1
        max_abs=max(max_abs,max(abs(x) for q in v for x in q))
    for _ in range(10):
        anchor,target=rng.sample(range(120),2)
        p,m=d.correlate(anchor,target)
        assert p==signed_dot(d.read(anchor),d.read(target)) and m==gmul(p,p)
        counter['anchor']+=1
    q=tuple(rng.randint(-4,4) for _ in range(8));q=q if q!=ZERO else (1,0,0,0,0,0,0,0)
    dot=signed_dot(q,q);anti=signed_dot(q,scale(-1,q))
    assert anti==tuple(-x for x in dot)
    assert gsquare(anti)==gsquare(dot)
    counter['sign']+=1

# Finite-width negative control: a seed that grows past int32 within one 30-cell string.
big=(1<<30,)+(0,)*7
z=Decoder([(big,big)]+[(ZERO,ZERO)]*3)
assert z.checked_read(LOOPS[0][0])==big
try: z.checked_read(LOOPS[0][6]);raise AssertionError('missing overflow')
except OverflowError:counter['overflow']+=1

# Intrinsic ambiguity: an unconstrained edit at n=27 is not implied by two seeds.
# Keep recurrence-constrained and edited-payload information accounting separate.
result={'status':'PASS','randomized_trials':N,'checks':counter,'failures':0,
 'max_absolute_seed_derived_coefficient':max_abs,
 'correlation_kind':'exact signed golden dot of two reconstructed payload quaternions, NOT original static 5-class magnitude_cpu',
 'storage_bits_nominal':{'4x2x8x32_seed_bits':2048,'four_5bit_offsets':20,'base_total':2068,'per_point_or_propagated_edit_bits_without_kind':5+8*32,'edit_kind_bit':1},
 'limitations':['No RTL synthesis or simulation','Python generates arbitrary-node outputs on demand: not constant-time or free','Seed representation only compresses recurrence-constrained sequences','Sparse edits require independent storage','Signed dot and squared dot are not the 600-cell magnitude_cpu static node-to-node unit-vertex alphabet','Arbitrary magnitude observation cannot distinguish global sign','Fixed coefficient width causes overflow; explicit checked_read rejects it','Difference depth is open and masks periodic wrap']}
out=Path(__file__).with_name('test_results.json');out.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
