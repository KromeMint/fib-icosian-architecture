# Sparse injection candidate — 120-node registered Fibonacci carrier

This addition implements one injection record per lane in a proposed clocked RTL module. **HDL not simulated, synthesized or measured.** The exact Python recurrence and finite-difference behavior was checked independently.

The carrier has four 30-node clock loops. Per lane, eight golden-coefficient pairs (two quaternion seeds) generate the derived string without 30 separate stored words.

A point injection adds a quaternion delta at a single position. A propagated injection adds F_(r+1) times the same delta at every subsequent position r >= 0. Finite forward differences at depth k are computed as the binomial sum over k+1 neighboring values. The signed golden correlation output uses the reconstructed target and movable anchor payloads. It is NOT the original five-class magnitude_cpu.

The new RTL adds 263 bits minimum per lane for a one-edit slot (256-bit delta, 5-bit coordinate, kind, valid). Four lanes add 1,052 bits before logic. A new injection replaces the prior edit in its lane. Reseeding clears the edit. This does not encode arbitrary independent writes at all 120 nodes.

The RTL uses a deliberately broad combinational binomial sum; this is a correctness-oriented candidate and may have high hardware area or unacceptable timing. The module checks signed 32-bit readout overflow; signed correlations preserve orientation which squared magnitude does not.

Run from repo root:
    sudo python3 prototypes/seed_decoder_rtl/python/test_injection.py

HDL simulation (not executed here), from prototypes/seed_decoder_rtl:
    sudo verilator --binary --timing -Wno-WIDTH --top-module iam_seed_decoder120_inject --Mdir build/inject rtl/iam_seed_decoder120_inject.sv

Run a dedicated testbench before asserting HDL correctness, then compare physical costs to the 120-word materialized baseline at an equivalent read throughput.
