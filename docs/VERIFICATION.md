# Verification ledger

## Four levels of evidence

1. **Mathematical identity:** exact algebra such as φ²=φ+1, reversibility of F, and commuting with additive C.
2. **Python model/oracle:** randomized or exhaustive checks against specified state models and stored JSON outputs, subject to the model assumptions.
3. **RTL simulation:** actual compiled SystemVerilog and testbench results, **not yet available for the three new prototypes**.
4. **FPGA implementation:** post-synthesis/post-route resource and timing reports, plus physical telemetry, **not yet available for this branch**.

These levels must never be conflated.

## Recorded model outcomes

| Area | Recorded results | Caveat |
|---|---|---|
| Paired RTL behavioral model | 2,000 forward, 2,000 reverse, 16 overflow controls | Python behavior, not RTL execution |
| Replicated 120 oracle | 120 fold, 120 recall, 120 Fibonacci reversal, 120 combined evolution | Exact algebraic oracle |
| Carrier-native 120 oracle | 160 randomized trials, 17,920 recurrence cells, 19,200 mapped reads, zero failures | No chiral multiplication; no HDL simulation |
| Hybrid 3-way test | 24 per configuration, all modeled checks pass | Different readout-port/time tradeoffs, no hardware timing |
| Nominal state declarations | 69,120 vs 30,992 bits | Not equivalent capacity or actual FF utilization |

The values above were taken from locally retained run records. Check them by invoking `scripts/run_checks.py`; the scripts may mutate their own result JSON files and some symbolic tests can be slow.

## Required unperformed tests

- Compile each SystemVerilog prototype with the matching upstream golden RTL dependency tree.
- Run complete HDL tests, including invalid ops and read-after-write ordering.
- Test nominal W=16, 24, 32 overflow, signed shifts, scale alignment and 15/30 fold/recall edge cases.
- Synthesize on a specified KV260 target with clock, XDC constraints and explicit operator sharing.
- Verify joint dynamic injection/readout rather than comparing static carrier coordinates.
- Provide reproducible build logs, SHA-pinned source version, timing closure and measured power.

## Known coverage gaps

The carrier-native RTL uses asynchronous read, ROM indexing and per-cycle variable addressing. Tools may synthesize costly mux logic instead of BRAM. Its paired golden transport is not integrated. The coefficient adders are necessary physical logic. No extra entropy, independent addressable memory, universal arithmetic throughput, or self-certification of arbitrary payload is implied by the successful oracles.

## New RTL evidence, 2026-11-05 (reported by HAILO)

HAILO reports successful nominal Verilator testbench runs for seed-only, combinational injection, serial injection and carrier-native 120. Further reports Task-2 serial-decoder state census matching `L(k)=(k+1)+(k+1)(k+2)/2+10` with zero residual at every depth 0..29. Invalid node/window: 4 cycles; depth-29 overflow: 500. Jip has not independently rerun these tests and raw logs are still pending. **Prior static text stating that RTL had never been simulated is historical and superseded by these reports**, but no synthesized FPGA claim follows. The separately reported carrier fault-control failure (FAIL=113) remains to be explained.
