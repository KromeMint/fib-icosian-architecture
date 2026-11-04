# Reproduce from a clean checkout

## 1. Python tests

Python 3.10+ and `sympy` are required for some symbolic scripts. Run the package-level test driver from the repository root:

```bash
sudo python3 -m pip install -r requirements.txt
sudo python3 scripts/run_checks.py
```

Use `sudo python3 scripts/run_checks.py --extended` to include the expensive symbolic unknown-time injection and dual-projection cases. The runner uses per-experiment timeouts, records exit status and never quietly upgrades a timed-out test to PASS. The benchmark scripts use deterministic seeds where specified. Their output JSON is retained alongside source for audit. Some scripts use imports of sibling files and are run with the appropriate experiment directory as CWD.

## 2. Carrier-native RTL (no upstream dependencies)

Use Verilator with SystemVerilog timing support. The bench and ROM expect the current directory to be `prototypes/carrier_native_120`, because `$readmemh` reads `rom/carrier_node_of.hex` relative to CWD.

```bash
sudo bash -c 'cd prototypes/carrier_native_120 && verilator --binary --timing --top-module tb_iam_fib_carrier120_top -Wno-WIDTH --Mdir obj_carrier -o carrier rtl/iam_fib_carrier120_top.sv tb/tb_iam_fib_carrier120_top.sv && ./obj_carrier/carrier'
```

This command is a proposed reproduction command. It has **not** been run in this ChatGPT environment.

## 3. Other RTL tops

The single-pair and replicated-120 designs instantiate `golden_tick`, whose upstream module dependencies include `golden_qmul`, `golden_mul`, `golden_add`, `golden_norm_full` and `golden_norm`. Get the actual upstream repo and pin a commit. Do not substitute unreviewed approximations. For instance:

```bash
sudo git clone https://github.com/KromeMint/icosian-lattice-computer.git upstream/icosian-lattice-computer
```

The upstream repo might require its own ROM working directory and HDL compile flags. See the accompanying prototype README and testbenches. Record the exact git SHA in `docs/PROVENANCE.md` before treating an RTL run as reproducible evidence.

## 4. Synthesis and comparison

Use identical W, clock target, memory style, reset requirements and observable workload; compare equivalent functions when making cost claims. Preserve the full Vivado `util_synth`, `util_impl`, `sta`, and `power` reports, and identify whether each number is measured, estimated or projected. A reduced nominal register count in a more restricted machine does not prove superior memory density for general data.
