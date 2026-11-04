# Movable correlation, magnitude and recovery

## Proposed readout

Given a reference unit quaternion r and a carrier node q, relative coordinate `u_r(q)=r^-1 q`. Unit left multiplication preserves inner products when applied to both operands. Sliding the anchor changes the chosen comparison frame without changing the underlying geometry. With real payload P(t) and known reference R(t), signed golden overlaps and recurrence residuals may recover deviations. **A magnitude class alone is not a unique node identifier.**

The upstream `magnitude_cpu.sv` computes 4·Re(U_i conjugate(U_j)) as an exact pair `(dot_a,dot_b)` and classifies fixed carrier-node inner products into five nonnegative magnitude groups. It reads fixed `machine_init.hex` carrier coordinates, **not** an arbitrary injected runtime payload. Integrating payload correlation requires a new signal path.

## Recovery as observability

For a chosen linear state update `C`, the signed observations `y_t=m(C^t Q)` form an observability matrix O=[m; mC; ...]. Full rank is necessary to recover arbitrary Q from those samples. A movable anchor changes m and can trade spatial channels against time steps, but multiple concurrent channels incur physical area/bandwidth. Prior scripts explore 1×4, 2×2, 4×1 observation schedules; actual area and throughput are unmeasured.

## Fibonacci constraints

If a 6-word quaternion string satisfies `Q[n+2]=Q[n+1]+Q[n]`, two seed quaternions determine the entire string. Thus 8 independent golden-field scalar components determine 24 components of a derived six-word sequence. That is **structural data reduction** for a constrained workload, not 16 extra independent values of free memory. A changed value creates residual `Q[n+2]-Q[n+1]-Q[n]`; nonzero residual detects inconsistent data but does not in general uniquely locate or correct multiple errors.

## Injection-time ambiguity

Unknown-time single-impulse reconstruction can be ambiguous for sign-limited or delayed observable channels. Never claim generic unique unknown-time or adversarial multi-injection recovery without extra assumptions and controls. Numerical condition numbers do not establish bounded-width reliability. Future RTL must expose signed observables and report saturation, rounding and overflow explicitly.

## Proposed next test

Fix resource budget (e.g. two signed overlap ports plus four 30-cell lanes). Inject a known distribution of values/times and separately unknown-to-decoder values/times; use the same information for every competing architecture. Compare exact state recovery, ambiguity, physical channel count, cycles, synthesized FF/LUT/BRAM/DSP and measured energy per successful reconstruction. Test sign, antipodes, full-cycle wrap, two injections, and invalid references.
