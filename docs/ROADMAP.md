# Engineering roadmap and release gates

**Gate A — functional proof:** compile all three RTL variants, run benches under Verilator, exercise W=16/32, confirm overflow reject, scale correction, read/hold, invalidation, 30-cycle reference mapping, and independent seed cases.

**Gate B — integrated signed dynamic correlation:** expose runtime payload/reference golden signed dot; implement reference anchor select and unknown-time injection decoder; test sign, antipode, ambiguity and multiple faults. Keep magnitude classes separate from signed coefficients.

**Gate C — fair area:** compare equivalent useful semantics under fixed platform/constraints. Separate 120 independent state pairs from four recurrence-constrained strings. Experiment with one, two and four shared chiral units and readout ports. Report register, LUT, BRAM, DSP, latency and fmax.

**Gate D — physical KV260:** pin tool and board versions, build bitstream, capture IO and timing traces, collect thermal/power measurement including idle baseline. Archive source SHA, XDC and reports.

**Gate E — memory capability:** define independently writable information and reconstruction oracle; quantify capacity versus seed redundancy and error model. Do not multiply distinguishable trajectories to imply more stored entropy.

## Current experimental candidate — compact registered seed decoder (2026-11-04)

See [`../prototypes/seed_decoder_120/`](../prototypes/seed_decoder_120/). Next, translate the verified direct Fibonacci index/depth rule into *clocked* RTL, separately account for integer multiplication, fast doubling latency and overflow, use an actual movable signed-payload correlation datapath, and synthesize against the full 120-node materialized reference at equal read rates. Preserve the distinction between recoverable correlated data and independently writable words. Current artifact is an exact Python model, not timing-verified RTL.

## Injection milestone

Tested sparse point and propagated injections in the exact Python decoder. A proposed register-based RTL implementation has been added at `prototypes/seed_decoder_rtl/rtl/iam_seed_decoder120_inject.sv`, awaiting HDL compilation, simulator validation, overflow/corner stress, and area/timing comparison. The current combinational binomial correction is a reference, not an optimized FPGA design.

### Next validation gate: HDL execution

Run the two supplied `prototypes/seed_decoder_rtl/tb/` testbenches against the common injection-capable core and seed-only adapter. Only after simulator checks pass should synthesis measure area, timing and energy, and should comparisons be made at equal read throughput. Current verification is exact Python semantics only.

### Next measurement gate — serial injection decoder v2

Compile and simulate the [serial injected decoder](../prototypes/seed_decoder_serial/), fix defects, establish randomized RTL-vs-Python equivalence, then synthesize and compare equal-precision, equal-query-throughput area and power against the combinational injection engine and 120-word materialized baseline. Mathematical-model checks alone are insufficient for timing/area/power conclusions.

### Prime performance readiness gate (M0)

Software correctness baseline: [benchmarks/prime_carrier_m0/](../benchmarks/prime_carrier_m0/), exact prime lists to 1M. NEXT: real clocked wheel-30 candidate filter linked to the 120-node carrier/registered seed interface, RTL simulation with independent prime oracle, and matched FPGA synthesis + measured watts. Do not use Python candidates/s as FPGA performance or proof that Fibonacci accelerates prime testing.

### 2026-11-05 Task 2 completed: RTL cycle census reported

Serial query latency is exactly quadratic in depth, with 505-cycle worst-case valid depth 29; HAILO measured all 30 depths and the ten-cycle FSM overhead. Next: raw log archival, fault-control triage, randomized RTL-vs-Python equivalence, and synthesizing serial vs combinational vs materialized implementations with equal work per second. Be careful that valid-query timing is data-independent but overflow/error paths are shorter.
