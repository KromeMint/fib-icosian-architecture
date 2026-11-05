# Fibonacci–Icosian Architecture

**Private research prototype · 120-node golden-quaternion carrier · Fibonacci/String Mathematics · exploratory RTL**

> **Verification notice:** This repository is an experimental research record, not a claim of independently amplified memory capacity, synthesized resource efficiency, or operational KV260 silicon results. Exact Python models have been exercised; the new prototype RTL has not been verified with an HDL simulator or synthesized. Distinguish mathematical identities, behavioral-model tests, RTL source, and physical measurements throughout.

## Research question

Can a 120-node icosian carrier supply its own **positional shift**, while golden arithmetic supplies Fibonacci recurrence, and can signed geometric observations plus String Mathematics recover information from an evolving state without replicating an independent conventional processor at every node?

The project explores three designs from this conversation: a **two-quaternion native recurrence**, a **120-node replicated baseline**, and a **carrier-native 4 × 30 spatial recurrence**. Supporting experiments compare static versus movable reference frames, signed overlaps, Fibonacci seed recovery, and injection residuals.

## Quick orientation

| Area | Current state | Where |
|---|---|---|
| Exact golden arithmetic / transport | Python experiments exercise values in Q(φ), g5·q·g6, recurrence and recovery | [`experiments/`](experiments/) |
| Reversible Fibonacci state | Mathematical identity F(A,B)=(B,A+B), F⁻¹(X,Y)=(Y−X,X) | [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) |
| Fixed / sliding correlation | Exact linear-observability experiments, not a connected payload RTL | [`docs/CORRELATION_AND_RECOVERY.md`](docs/CORRELATION_AND_RECOVERY.md) |
| Two-word RTL | Prototype with load, advance, reverse, tick and combined modes | [`prototypes/single_pair/`](prototypes/single_pair/) |
| Replicated 120-word-pair RTL | Full-parallel semantic baseline | [`prototypes/replicated_120/`](prototypes/replicated_120/) |
| Carrier-native 120-node RTL | Four open 30-cell Fibonacci strings, canonical tick addressing, injection + suffix regeneration | [`prototypes/carrier_native_120/`](prototypes/carrier_native_120/) |
| RTL simulation / FPGA synthesis | **Not performed for these new prototypes** | [`docs/VERIFICATION.md`](docs/VERIFICATION.md) |
| Original source relationship | Uses canonical tick from original icosian lattice repository | [`docs/PROVENANCE.md`](docs/PROVENANCE.md) |
| Research notebooks / DOCX | Included verbatim | [`docs/research/`](docs/research/) |

## Key mathematical construction

Let φ=(1+√5)/2, φ²=φ+1. Golden scalars are represented exactly as a+bφ; golden quaternions have four such components. The existing chiral map is C(Q)=g₅Qg₆ where g₅ and g₆ are the exact unit quaternions documented in the upstream `rtl/golden_tick.sv`.

**Value recurrence:** F(A,B)=(B,A+B), F⁻¹(A,B)=(B−A,A). Since C is additive and Q(φ)-linear, F(CA,CB)=(C,C)F(A,B). Therefore Fibonacci recurrence and chiral transport commute algebraically. On integer-coefficient quaternion seed pairs A,B, multiplication by φ updates the packed state A+φB → B+φ(A+B); this does **not** pack two arbitrary Q(φ)-quaternions into one without additional dimensions.

**Spatial recurrence:** From the original carrier's selected C permutation arise four disjoint 30-cycles. Their position shift E can encode the relation `(E² − E − I)Q=0` on the *valid open window* of each cycle. Validity prevents the 30th-to-first edge from introducing a spurious cyclic Fibonacci relation. Thus each active string's later values are determined by two seed quaternions; the topology supplies indexing, while **actual adders remain necessary**.

**Observation:** Relative unit-quaternion coordinates and signed golden overlaps can constrain an injected payload. Magnitude is not a unique address: its five classes lose sign and merge multiple nodes. See correlation documentation for assumptions and unproven hardware integration.

## Reproduce the verified software experiments

Requires Python 3.10+; `sympy` for symbolic reconstruction tests. From repository root:

```bash
sudo python3 -m pip install -r requirements.txt
sudo python3 scripts/run_checks.py
```

This invokes the lightweight exact-model checks; add `--extended` for expensive symbolic injection/dual-projection cases, with per-test timeout and an explicit status summary. Some exploratory scripts are long-running: the runner distinguishes completed, failed, and timed-out checks. The stored JSON reports in `results/` and prototype subdirectories are earlier run records, **not** a substitute for running the programs again. See [`docs/REPRODUCE.md`](docs/REPRODUCE.md).

### RTL simulation (not yet verified)

The 120-node spatial design is self-contained and can be tried with Verilator from its prototype directory:

```bash
sudo verilator --binary --timing --top-module tb_iam_fib_carrier120_top -Wno-WIDTH --Mdir obj_carrier -o carrier rtl/iam_fib_carrier120_top.sv tb/tb_iam_fib_carrier120_top.sv
sudo ./obj_carrier/carrier
```

The two-quaternion and replicated tops **require** `golden_tick` and its upstream golden ALU dependencies. Obtain the upstream source at a pinned Git commit before simulation. These commands are proposed reproduction paths, not commands already executed here. See [`docs/REPRODUCE.md`](docs/REPRODUCE.md) for setup and caveats.

## What the current numbers mean

The replicated design has nominal register-payload declarations equivalent to **69,120 bits**, representing 120 independently writable pairs of golden quaternions plus scales (at 32-bit coefficient width). The carrier-native design declares **30,992 bits** of nominal state, including one quaternion per node, validity, four lane scales and length counters: **55.162% fewer nominal bits**. **These designs do not have equivalent information capacity or functionality:** the carrier-native version represents four Fibonacci-constrained strings, not 120 independent free-data seed pairs; its prototype does not contain the arbitrary-payload chiral multiplication datapaths or movable correlation circuitry. These are counts from RTL architecture, not post-synthesis registers or energy.

## Project status / engineering decisions

- **Established algebra:** golden φ identities; reversible paired Fibonacci recurrence; C^15=-I and C^30=I for selected unit-quaternion chiral operator; recurrence commutes with C.
- **Model-tested:** exact arithmetic state evolution and recovery in defined observable/seed models; four carrier loops mapped from canonical permutation; injection, invalidation, regeneration; fixed-width overflow controls in behavioral tests.
- **RTL authored only:** individual and distributed modules/testbenches; no compiler-level or FPGA test results for these new files.
- **Unverified hypothesis:** physical cost advantage, observability with real data paths, unknown-time/multi-injection robustness, independent writable-memory amplification, and 120-node dynamic signed-correlation integration.

## Directory map

```text
experiments/                 Original mathematical tests and benchmark drivers
results/                     Archived JSON output from experiments
prototypes/single_pair/      Paired Fibonacci + chiral RTL, TB, behavioral oracle
prototypes/replicated_120/   Full-parallel 120-node RTL, TB, behavioral oracle
prototypes/carrier_native_120/ Four 30-node spatial strings, ROMs, RTL, TB, oracle
docs/                        Architecture, recovery, verification, research agenda, provenance
docs/research/               Original DOCX research records, CSV and figures
scripts/                     One-command Python reproducibility runner
```

## Source, rights and scope

This is an independent **private research staging project** derived from work in [`KromeMint/icosian-lattice-computer`](https://github.com/KromeMint/icosian-lattice-computer). The upstream operator constants and permutation semantics are attributed there. **No public release or relicensing is authorized by this staging package**; see [`NOTICE.md`](NOTICE.md). Keep repository visibility **private** unless the owner explicitly changes that decision.

## Follow-up: seed-registered arbitrary node/depth decoder (2026-11-04)

The [seed_decoder_120 model](prototypes/seed_decoder_120/) tests a more compact representation of the same recurrence-constrained four-loop workload: eight golden-quaternion seeds plus four index offsets, arbitrary-node and arbitrary finite-difference depth queries, one-off or propagated edits, and movable **payload** correlation. A direct `tree_fast` read uses `Δ^k Q(i)=Q(i-k)` for unmodified strings; sparse corrections are computed analytically. Deterministic Python tests verify 148,800 tree cells and 9,600 arbitrary physical-node reads, with edited and sign-sensitive controls. The 2,068-bit base count excludes datapath and injection memory and is not an arbitrary-data capacity claim. **No hardware area or timing is asserted.**

## 2026-11-04: sparse injected-state experiment

The [new injection model and RTL candidate](prototypes/seed_decoder_rtl/INJECTION.md) implement point and Fibonacci-propagated injection with exact finite-difference reconstruction and movable signed correlation. Python tested: 93,000 tree cells and 6,000 edited node reads, no assertion failures. **RTL is authored but not simulated; no synthesis or FPGA measurements are claimed.**

### Seed-only clocked RTL integration

The [`seed_decoder_rtl`](prototypes/seed_decoder_rtl/) directory now includes both an injection-capable candidate and a seed-only wrapper with matching interface and separate testbench. **Both await HDL compilation and simulation; the recorded Python validation is not RTL execution.**

## Sequential injection-correction candidate (2026-11-04)

A [serial sparse-injection decoder](prototypes/seed_decoder_serial/) replaces unrolled binomial correction with one 64-bit difference-subtraction microstep per clock. The exact Python oracle passed 27,900 correction cases and 2,752,800 scalar microsteps. The correction can require 495 microcycles; **this RTL candidate is not yet HDL-simulated or synthesized**.

## Prime integration benchmark M0 — software baseline

The [M0 wheel-30 carrier-mapping benchmark](benchmarks/prime_carrier_m0/) independently verifies all primes below 10k, 100k and 1M using the canonical 120-node carrier permutation. It runs entirely in Python and does **not** use Fibonacci seed decoding for primality or measure KV260 prime-finding throughput.

## HAILO Task 2: measured serial RTL latency (2026-11-05)

HAILO reported 30/30 exact cycle-count matches for the serial decoder: `L(k)=(k+1)+(k+1)(k+2)/2+10`. At depths 0, 10, and 29, the full valid queries require 12, 87 and 505 cycles, respectively. Early invalid address/window rejection takes 4 cycles; depth-29 overflow takes 500 cycles. Valid non-overflow query timing does not depend on edit presence; error/overflow timing **does** differ, so the full interface is not constant-time. This is Verilator measurement as reported by HAILO, not Jip's independent simulation or a physical FPGA benchmark. See [cycle census](prototypes/seed_decoder_serial/TASK2_LATENCY.md) and [full depth table](prototypes/seed_decoder_serial/python/task2_latency.json).
