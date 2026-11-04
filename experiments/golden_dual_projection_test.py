from pathlib import Path
#!/usr/bin/env python3
"""Second signed channel against exact gold quaternion tick, separate from silicon RTL."""
import contextlib,io,runpy,random,json
with contextlib.redirect_stdout(io.StringIO()): d=runpy.run_path(str(Path(__file__).with_name('golden_unknown_injection_recovery.py')))
s=d['s'];C=d['C'];CP=d['CP'];simp=d['simp'];T=d['T'];rng=random.Random(1212)
I=s.eye(4)
for chans in [[0],[0,1],[0,1,2]]:
    probes=[s.eye(4).row(i) for i in chans]
    rows=[]
    for k in range(4):
        for p in probes:rows.append(p*CP[k])
    # Need first 4 linearly independent rows, and record number of phases necessary.
    test=[];basis=[];r=0
    for k in range(4):
        test.extend(p*CP[k] for p in probes)
        rank=s.Matrix.vstack(*test).rank()
        if rank==4:break
    print('channels',chans,'minimum_phases',k+1,'rank',rank)
    if rank!=4:continue
    # Select any four independent rows to obtain inverse; use inv over exact algebra
    chosen=[]
    for i,row in enumerate(test):
        if s.Matrix.vstack(*(chosen+[row])).rank()>len(chosen):chosen.append(row)
        if len(chosen)==4:break
    O=s.Matrix.vstack(*chosen);oinv=O.inv().applyfunc(simp)
    # For each candidate tau, reconstruct from four independent selected rows in sequence
    # We choose observations at k=0,...,min_phases-1, all requested channels.
    picked=[]
    for k2 in range(k+1):
        for j,p in enumerate(probes):
            v=p*CP[k2]
            if v in chosen: # compare via exact equality, remove only one
                ii=chosen.index(v)
                if ii not in [x[0] for x in picked]:picked.append((ii,k2,j))
    picked=sorted(picked)
    def measured(eta,tau):
        return [[s.Integer(0) if t<tau else simp((p*CP[t-tau]*eta)[0]) for p in probes] for t in range(T)]
    def recovered(y):
        cand=[]
        for tau in range(T-k):
            if any(any(v!=0 for v in line) for line in y[:tau]):continue
            obs=[None]*4
            for ii,k2,j in picked:obs[ii]=y[tau+k2][j]
            eta=(oinv*s.Matrix(obs)).applyfunc(simp)
            if eta==s.zeros(4,1):continue
            if all(all(simp((p*CP[t-tau]*eta)[0]-y[t][j])==0 for j,p in enumerate(probes)) for t in range(tau,T)):
                cand.append((tau,tuple(eta)))
        return cand
    hist={};miss=0;amb=[]
    for trial in range(60):
        eta=s.Matrix([rng.randint(-2,2)+rng.randint(-2,2)*d['phi'] for _ in range(4)])
        if eta==s.zeros(4,1):continue
        tau=rng.randrange(4,27)
        res=recovered(measured(eta,tau));hist[len(res)]=hist.get(len(res),0)+1
        if (tau,tuple(eta)) not in res:miss+=1
        if len(res)!=1:amb.append((trial,tau,[t for t,_ in res]))
    print('random60',hist,'miss',miss,'ambig',amb[:5])
