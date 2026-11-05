# HAILO Task 2 — Serial decoder cycle census (reported 2026-11-05)

**Evidence:** HAILO's Verilator testbench measurements, relayed by the Captain. Jip has not independently run Verilator and raw command/log traces are still pending. This is a measured RTL-simulation claim, not an FPGA or power measurement.

## Valid non-overflowing queries

Full request-to-observed-valid latency at depth `k`:

```text
L(k) = (k+1) + (k+1)(k+2)/2 + 10
```

HAILO measured **zero residual at every depth 0..29**. Confirmed points: k=0 → 12 cycles; k=10 → 87; k=29 → 505.

The ten-cycle overhead is fully accounted for:

| FSM component | Cycles |
|---|---:|
| IDLE (accept and observation edge) | 2 |
| SELECT (target + anchor) | 2 |
| FINISH (target + anchor) | 2 |
| Anchor SAMPLE and DIFF at k=0 | 2 |
| DOT | 1 |
| RESP | 1 |
| **Total** | **10** |

The deepest target takes 30 SAMPLE cycles plus 465 DIFF cycles: **495** correction cycles. A state census of 31 SAMPLE and 466 DIFF is **497** because it also includes two anchor correction cycles; the full query is 505 cycles.

## Error / exception paths

| Query class | Measured cycles | Meaning |
|---|---:|---|
| Invalid node ID ≥ 120 | 4 | Early SELECT rejection |
| Invalid finite-string overrun: position+depth ≥ 30 | 4 | Prevents wrap |
| Arithmetic overflow at depth 29 | 500 | Aborts at target FINISH; skips subsequent anchor/correlation work |

The 500-cycle overflow path is **not** a contradiction of 505-cycle valid path; five cycles of post-target work are omitted.

## Timing, throughput, and security caveats

Valid queries are serial: `query_ready` is asserted only in IDLE; no overlap/pipelining. At clock frequency `fclk`, the non-overlapped sustained accepted-query rate is approximately `fclk/L(k)` for a fixed-depth stream, subject to handshake details. This is a symbolic rate, not a measured FPGA throughput.

The correction DIFF loop traverses the finite difference state irrespective of whether an injection is active, so the **valid, non-overflowing correction path** has data-independent cycle count for fixed depth. It is **not appropriate to claim the whole interface is constant-time**: invalid inputs and overflows terminate early. Overflow depends on data and exposes a timing distinction unless masked at the protocol boundary.

The fundamental scaling is quadratic in k: the difference bank is revisited from order 0 for each sample, giving a triangular number of DIFF iterations. Compare this *actual* worst-case 505-cycle workload to unrolled arithmetic only in matched-precision/throughput synthesis.

## Remaining evidence requirements

- Archive original HAILO Verilator version, exact command line, source HEAD, runtime logs and measurement harness.
- Confirm cycle-boundary convention when using results externally.
- Follow-on RTL-vs-oracle randomized equivalence for signed payloads, all nodes, both edit modes, finite boundaries and overflow.
- Quantify LUT/FF/DSP/BRAM, fmax, full throughput, and energy/query on KV260 rather than extrapolating from RTL-cycle counts.
