from pathlib import Path
"""Exact Q(phi) simulation of fixed/movable golden-quaternion observers and Fibonacci overlay.

Based on the generator numerators in rtl/golden_tick.sv. NOT an RTL or silicon test.
The reference anchors 1,i,j,k are vertices of the 600-cell (Q8 subgroup).
The finite Fibonacci string is generated from two independent quaternion seeds.
"""
from fractions import Fraction as F
from dataclasses import dataclass
from functools import lru_cache
from random import Random
import json

@dataclass(frozen=True)
class G:
    a: F = F(0)
    b: F = F(0)
    def __post_init__(self):
        object.__setattr__(self,'a',F(self.a));object.__setattr__(self,'b',F(self.b))
    def __add__(self,o):
        o=cast(o);return G(self.a+o.a,self.b+o.b)
    __radd__=__add__
    def __neg__(self):return G(-self.a,-self.b)
    def __sub__(self,o):return self+-cast(o)
    def __rsub__(self,o):return cast(o)+-self
    def __mul__(self,o):
        o=cast(o);return G(self.a*o.a+self.b*o.b,self.a*o.b+self.b*o.a+self.b*o.b)
    __rmul__=__mul__
    def inv(self):
        den=self.a*self.a+self.a*self.b-self.b*self.b
        if den==0:raise ZeroDivisionError()
        return G((self.a+self.b)/den,-self.b/den)
    def __truediv__(self,o):return self*cast(o).inv()
    def __repr__(self):return f'({self.a}+{self.b}phi)'

def cast(x):return x if isinstance(x,G) else G(x)
Z=G();ONE=G(1);PHI=G(0,1)
I=(ONE,Z,Z,Z);J=(Z,ONE,Z,Z);K=(Z,Z,ONE,Z);L=(Z,Z,Z,ONE)
BASIS=(I,J,K,L)

def qmul(p,q):
    a,b,c,d=p;w,x,y,z=q
    return (a*w-b*x-c*y-d*z,a*x+b*w+c*z-d*y,a*y-b*z+c*w+d*x,a*z+b*y-c*x+d*w)

def qadd(a,b):return tuple(x+y for x,y in zip(a,b))
def qneg(a):return tuple(-x for x in a)
def qscale(a,s):return tuple(x*s for x in a)
def qdot(a,b):return sum((x*y for x,y in zip(a,b)),Z)

# RTL g5, g6 numerator pairs divided by 2.
g5=(G(0,-1)/2,G(-1)/2,G(1,-1)/2,Z)
g6=(G(1)/2,G(0,-1)/2,Z,G(1,-1)/2)
def tick(q):return qmul(qmul(g5,q),g6)

def evolve(q,t):
    for _ in range(t):q=tick(q)
    return q

def rank(A):
    A=[list(r) for r in A];p=0
    for c in range(len(A[0])):
        k=next((i for i in range(p,len(A)) if A[i][c]!=Z),None)
        if k is None:continue
        A[p],A[k]=A[k],A[p];inv=A[p][c].inv();A[p]=[v*inv for v in A[p]]
        for i in range(len(A)):
            if i!=p and A[i][c]!=Z:
                coeff=A[i][c];A[i]=[u-coeff*v for u,v in zip(A[i],A[p])]
        p+=1
        if p==len(A):break
    return p

def invert(A):
    n=len(A);assert all(len(r)==n for r in A)
    aug=[list(row)+[ONE if i==j else Z for j in range(n)] for i,row in enumerate(A)]
    for col in range(n):
        k=next((i for i in range(col,n) if aug[i][col]!=Z),None)
        if k is None:raise ValueError('singular')
        aug[col],aug[k]=aug[k],aug[col];fac=aug[col][col].inv();aug[col]=[v*fac for v in aug[col]]
        for row in range(n):
            if row==col:continue
            fac=aug[row][col]
            if fac!=Z:aug[row]=[v-fac*w for v,w in zip(aug[row],aug[col])]
    return [r[n:] for r in aug]

def matvec(A,x):return tuple(sum((a*b for a,b in zip(row,x)),Z) for row in A)

def observer_matrix(schedule):
    return [[qdot(anchor,evolve(q,t)) for q in BASIS] for anchor,t in schedule]

SCHEDULES={
 'fixed_center_4_ticks':[(I,t) for t in range(4)],
 'movable_4_anchors_1_tick':[(anchor,0) for anchor in BASIS],
 'hybrid_2_anchors_2_ticks':[(I,0),(J,0),(K,1),(L,1)],
}

def observation(schedule,q):return tuple(qdot(anchor,evolve(q,t)) for anchor,t in schedule)

def sample_quaternion(rng):
    return tuple(G(rng.randrange(-3,4),rng.randrange(-3,4)) for _ in range(4))

def fibonacci(seed0,seed1,length):
    rows=[seed0,seed1]
    while len(rows)<length:rows.append(qadd(rows[-1],rows[-2]))
    return rows[:length]

def validate():
    rng=Random(20261104);trials=60;result={}
    assert all(evolve(b,15)==qneg(b) and evolve(b,30)==b for b in BASIS)
    for name,schedule in SCHEDULES.items():
        A=observer_matrix(schedule);r=rank(A);errors=0;memory_errors=0
        if r==4: Ainv=invert(A)
        for _ in range(trials):
            q=sample_quaternion(rng)
            if evolve(q,30)!=q or evolve(q,15)!=qneg(q):memory_errors+=1
            y=observation(schedule,q)
            if r==4 and matvec(Ainv,y)!=q:errors+=1
        result[name]={'rank':r,'observations_per_quaternion':len(schedule),'elapsed_ticks':max(t for _,t in schedule)+1,'trials':trials,'reconstruction_errors':errors if r==4 else None,'fold_recall_errors':memory_errors}
    # Fibonacci string: 5 words, two arbitrary independent golden-quaternion seeds.
    # The recurrence is a CONDITION on the input, not free new information.
    fib_trials=60;errors=0;residual_errors=0;corrupt_detected=0;unconstrained_rejection=0
    schedule=SCHEDULES['fixed_center_4_ticks'];Ainv=invert(observer_matrix(schedule))
    for _ in range(fib_trials):
        s0=sample_quaternion(rng);s1=sample_quaternion(rng);words=fibonacci(s0,s1,5)
        r0=matvec(Ainv,observation(schedule,words[0]));r1=matvec(Ainv,observation(schedule,words[1]))
        rebuilt=fibonacci(r0,r1,5)
        if rebuilt!=words:errors+=1
        if any(qadd(words[i],words[i+1])!=words[i+2] for i in range(3)):residual_errors+=1
        wrong=list(words);wrong[3]=qadd(wrong[3],(ONE,Z,Z,Z))
        if any(qadd(wrong[i],wrong[i+1])!=wrong[i+2] for i in range(3)):corrupt_detected+=1
        independent=[sample_quaternion(rng) for _ in range(5)]
        if any(qadd(independent[i],independent[i+1])!=independent[i+2] for i in range(3)):unconstrained_rejection+=1
    result['fibonacci_5_word_string']={
        'trials':fib_trials,'arbitrary_seed_quaternions':2,'word_count':5,
        'independent_goldfield_components':8,
        'general_unconstrained_goldfield_components':20,
        'observations_for_exact_recovery_with_known_recurrence':8,
        'observations_independent_words_without_recurrence':20,
        'reconstruction_errors':errors,'valid_recurrence_errors':residual_errors,
        'deliberate_corruptions_detected':corrupt_detected,'out_of_model_sequences_rejected':unconstrained_rejection,
        'note':'The 8-vs-20 reduction is valid only when both encoder and decoder know the recurrence. It is not extra independent memory.'
    }
    # Redundant readout suppression: with same 4 scalar readings per quaternion, change scheduling.
    # Test magnitude-only single-anchor antipodal ambiguity with nonzero test q.
    q=sample_quaternion(rng)
    sq=[v*v for v in observation(schedule,q)]
    sn=[v*v for v in observation(schedule,qneg(q))]
    result['magnitude_only_antipodal_blind']={'pass':sq==sn}
    # Quaternion phi-normalized sequence S_n = phi^n q. E-phi I exactly zero.
    q=sample_quaternion(rng);seq=[qscale(q,PHI**0) if False else q]
    for _ in range(4):seq.append(qscale(seq[-1],PHI))
    result['phi_tuned_string_zero_residual']={'pass':all(qadd(seq[i+1],qneg(qscale(seq[i],PHI)))==(Z,Z,Z,Z) for i in range(4))}
    return result

if __name__=='__main__':
    res=validate();print(json.dumps(res,indent=2));
    with open(str(Path(__file__).resolve().parents[1]/'results/golden_fib_coordinate_results.json'),'w') as f:json.dump(res,f,indent=2)
