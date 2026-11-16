from pathlib import Path
#!/usr/bin/env python3
"""Exact software reference test for golden-quaternion compute + reversible state holding.

Based on KromeMint/icosian-lattice-computer rtl/golden_tick.sv.
This script does NOT simulate RTL or validate a physical FPGA.
"""
from fractions import Fraction as F
import random, json
import sympy as sp

# Exact golden elements a+b*phi, stored as rational coefficient pairs.
def G(a=0,b=0): return (F(a),F(b))
Z=G(); U=G(1); PHI=G(0,1)
def add(a,b):return a[0]+b[0],a[1]+b[1]
def neg(a):return -a[0],-a[1]
def sub(a,b):return add(a,neg(b))
def mul(a,b):
    A,B=a;C,D=b
    return (A*C+B*D,A*D+B*C+B*D) # phi^2 = phi+1
def sc(a,k):return a[0]*k,a[1]*k
def qadd(a,b):return tuple(add(x,y) for x,y in zip(a,b))
def qneg(q):return tuple(neg(x) for x in q)
def qsub(a,b):return qadd(a,qneg(b))
def qmul(a,b):
    w,x,y,z=a; W,X,Y,Z=b
    return (sub(sub(sub(mul(w,W),mul(x,X)),mul(y,Y)),mul(z,Z)),
            sub(add(add(mul(w,X),mul(x,W)),mul(y,Z)),mul(z,Y)),
            add(sub(add(mul(w,Y),mul(y,W)),mul(x,Z)),mul(z,X)),
            add(sub(add(mul(w,Z),mul(x,Y)),mul(y,X)),mul(z,W)))
# Exact generators (numerator pairs over 2) from golden_tick.sv
g5=tuple(sc(x,F(1,2)) for x in (G(0,-1),G(-1),G(1,-1),G()))
g6=tuple(sc(x,F(1,2)) for x in (G(1),G(0,-1),G(),G(1,-1)))
def tick(q):return qmul(qmul(g5,q),g6)

def qzero():return (Z,Z,Z,Z)
def basis(i):return tuple(U if j==i else Z for j in range(4))
def randq(rng):return tuple(G(rng.randint(-3,3),rng.randint(-3,3)) for _ in range(4))
def serial(q):return [[str(x[0]),str(x[1])] for x in q]
# Represent exact observability matrix in QQ(sqrt(5)) via rational pairs.
phi=(1+sp.sqrt(5))/2
def number(x):return sp.Rational(x[0].numerator,x[0].denominator)+sp.Rational(x[1].numerator,x[1].denominator)*phi
# Critical Hamilton orientation and associativity gates (historical j-sign defect).
basis_one,basis_i,basis_j,basis_k=[basis(j) for j in range(4)]
assert qmul(basis_i,basis_j)==basis_k
assert qmul(basis_i,basis_k)==qneg(basis_j)
assert qmul(basis_k,basis_i)==basis_j
assert all(qmul(q,q)==qneg(basis_one) for q in (basis_i,basis_j,basis_k))
assert all(qmul(qmul(a,b),c)==qmul(a,qmul(b,c))
           for a in (basis_one,basis_i,basis_j,basis_k)
           for b in (basis_one,basis_i,basis_j,basis_k)
           for c in (basis_one,basis_i,basis_j,basis_k))
print("PASS independent basis-orientation and 64 associativity gates")
B=[basis(j) for j in range(4)]
obs_rows=[]
for t in range(4):
    obs_rows.append([number(B[j][0]) for j in range(4)])
    B=[tick(v) for v in B]
O=sp.Matrix(obs_rows); assert O.det()!=0
Oinv=O.inv()

rng=random.Random(20261104)
loops=120
fail=[]; foldfail=0; restorefail=0; recoverfail=0; arithmeticfail=0
for trial in range(loops):
    # A,B are independent writable golden quaternion payloads.
    A,B=randq(rng),randq(rng)
    # Useful arithmetic: quaternion addition and noncommutative product.
    S=qadd(A,B); P=qmul(A,B)
    # Independently validate multiplication via distributivity using an arbitrary C.
    D=randq(rng)
    if qmul(A,qadd(B,D)) != qadd(qmul(A,B),qmul(A,D)):arithmeticfail+=1
    # Write arithmetic result to a register and evolve it in place through a reversible tick.
    memory=P
    y=[]
    for t in range(30):
        if t<4:y.append(number(memory[0]))
        memory=tick(memory)
        if t==14 and memory!=qneg(P):foldfail+=1
    if memory!=P:restorefail+=1
    # recover the freshly computed 4-component payload from four time samples
    recovered=Oinv*sp.Matrix(y)
    if any(sp.simplify(recovered[i]-number(P[i]))!=0 for i in range(4)):recoverfail+=1
    if trial==0:
        example={"input_A":serial(A),"input_B":serial(B),"computed_product":serial(P),"temporal_observations":[str(x) for x in y],"recovered_product":[str(sp.simplify(x)) for x in recovered]}

# Check whether injecting into a reference stream produces a predictable exact quaternion residual.
residual_fail=0
for _ in range(loops):
    q=randq(rng); eta=randq(rng)
    next_state=qadd(tick(q),eta)
    residual=qsub(next_state,tick(q))
    if residual!=eta:residual_fail+=1

result={
"test":"Golden-quaternion compute / write / 30-tick retention / signed temporal recovery",
"source":"KromeMint/icosian-lattice-computer rtl/golden_tick.sv (generator values)",
"mode":"exact software arithmetic model, not Verilator or FPGA",
"trials":loops,"passes":{"quaternion_distributivity":loops-arithmeticfail,"fold_at_15":loops-foldfail,"stored_product_recalled_at_30":loops-restorefail,"product_recovered_from_4_partial_readings":loops-recoverfail,"injection_recovered_from_quaternion_string_residual":loops-residual_fail},
"observability_determinant":str(sp.simplify(O.det())),
"example":example,
"caveats":["All computation is exact software reference math; no new RTL simulation.","The four signed real-component observations are not yet wired as payload readout in magnitude_cpu.sv.","The product is stored in a modeled register; no independent memory expansion or performance advantage is demonstrated.","Finite RTL word widths and overflow were not modeled."]}
assert all(v==loops for v in result['passes'].values()), result
with open(str(Path(__file__).resolve().parents[1]/'results/golden_compute_memory_integrated_results.json'),'w') as f:json.dump(result,f,indent=2)
print(json.dumps({k:v for k,v in result.items() if k!='example'},indent=2))
