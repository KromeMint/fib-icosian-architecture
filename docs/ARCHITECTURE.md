# Architecture and operator semantics

## Arithmetic substrate

A golden scalar x=a+bφ (φ²=φ+1) has exact pair arithmetic: `(a,b)+(c,d)=(a+c,b+d)` and `(a,b)(c,d)=(ac+bd,ad+bc+bd)`. A quaternion has four independent golden scalar coordinates (w,x,y,z), implemented as eight signed coefficient lanes plus an optional dyadic exponent s. Numerical value is `numerators / 2^s`; checking equality of differently scaled words requires aligning scales without overflow.

## Geometric evolution

The upstream operator `C(Q)=g5 Q g6` uses g5=[(0,-1),(-1,0),(1,-1),(0,0)]/2 and g6=[(1,0),(0,-1),(0,0),(1,-1)]/2 in exact golden coefficient notation. Selected generator orders yield C^15=-I, C^30=I. The carrier permutation is induced on the 120 unit-quaternion vertex coordinates; that is **not** identical to routing arbitrary data as a pure permutation.

## Fibonacci state evolution

`F(A,B)=(B,A+B)` is a reversible linear map; `F^-1(X,Y)=(Y-X,X)`. C is additive, so `(C,C) F = F (C,C)` on exact pairs. In a restricted integer-coefficient representation, `(A,B)` maps to `Q=A+φB`; multiplication by φ implements the coefficient shift `(A,B)->(B,A+B)` because φ²=φ+1. Do not generalize that packing to two independent Q(φ) inputs without expanding state dimension.

## Spatial realization

The selected tick permutes 120 nodes into 4 disjoint cycles, each length 30. `carrier_native_120` orders storage along those cycles and stores one quaternion per node. At generation, node p receives `Q[p-1]+Q[p-2]` where p=2..29. Each lane has validity and a length counter, and **does not** use the cyclic 29→0 transition as a valid recurrence edge. An injection at position p replaces the value, invalidates descendants p+1..29, and regeneration reconstructs the suffix if sufficient parents remain. If p=0, SEED1 is required before generation resumes.

## Two intentionally different baselines

`replicated_120` evolves 120 independently seedable `(A,B)` pairs; `carrier_native_120` stores four correlated finite strings. They differ in independent degrees of freedom and ability to run `golden_tick` on arbitrary values. Their nominal bit difference is a design tradeoff, **not** arbitrary data compression or a fair iso-functionality FPGA result.

## Next integrated design

Build a time-multiplexed or small-port chiral transport shared among lanes, a movable reference anchor with signed golden overlap ports, reference/injection comparisons, recurrence residuals, and bounded-width tests. Specify scheduling and pipeline latency before area comparisons. Keep the reference ROM static unless dynamic reference updates are an explicit requirement.
