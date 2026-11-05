# Serial correction engine candidate (v2)

**Verification:** the exact Python scalar algorithm passed 27,900 exhaustive point/propagating injection cases, traversing 2,752,800 explicit serial microsteps plus 120 randomized golden-quaternion tree checks. The RTL and testbench are **authored but not HDL-simulated or synthesized**.

Four canonical 30-node carrier loops use two stored golden-quaternion seeds and an optional single edit per lane. A query selects a physical node, finite tree depth, and movable anchor node. The existing ROM at `../seed_decoder_rtl/rom/node_to_linear.hex` maps node ID to lane/position; the recurrence does not wrap the 30-node carrier.

The previous correction used an unrolled combinational binomial sum. The sequential engine samples a scalar point impulse or causal Fibonacci impulse, then updates successive differences using **one signed 64-bit subtraction per DIFF cycle** and 30 stored signed 64-bit previous differences. The resulting correction coefficient multiplies the edit's eight exact golden coefficients. The base tree is reconstructed from `Δ^k Q_i=Q_(i-k)`. A movable payload anchor is reconstructed separately at depth zero and paired with the target using a signed golden dot.

At depth k, correction needs (k+1)+(k+1)(k+2)/2 microcycles; worst case k=29: **495** correction cycles, excluding SELECT, FINISH, anchor reconstruction and DOT. The extra 30x64 scalar registers cost **1,920 nominal bits**. Seed registers, edit records, ROM, control, intermediate state, wide seed multipliers and wide signed-dot circuitry remain material costs. This is an architectural latency/logic tradeoff, **not a demonstrated net area, throughput, energy, or power gain**.

## Reproducibility

From repo root: `sudo python3 prototypes/seed_decoder_serial/python/test_serial_reference.py`.

For HDL simulation, from `prototypes/seed_decoder_rtl`:

```bash
sudo verilator --binary --timing -Wno-WIDTH --top-module tb_iam_seed_decoder120_serial --Mdir build/serial ../seed_decoder_serial/rtl/iam_seed_decoder120_serial.sv ../seed_decoder_serial/tb/tb_iam_seed_decoder120_serial.sv
sudo ./build/serial/Vtb_iam_seed_decoder120_serial
```

The simulation commands have not been executed in this environment. Use them as a starting point for debugging, not as proof that the RTL passes.

One edit record per lane is not arbitrary independent-node storage. Overflow is flagged for output golden coefficients outside signed 32-bit range. The signed golden dot is between reconstructed payloads, not the previous static-icosian five-class geometric magnitude reader.

**Next gate:** compile, simulate and resolve RTL defects; verify against randomized independent Python vectors; synthesize serial and combinational designs at equal precision and throughput; measure LUT/FF/DSP/BRAM and critical path on KV260 before any physical claims.

## HAILO's first cycle-level RTL measurements

For valid non-overflowing depth-k requests, HAILO measured `(k+1)+(k+1)(k+2)/2+10` cycles, exact for all depths 0..29: 12 cycles at depth 0, 87 at 10, 505 at 29. Invalid node/window: 4 cycles; overflow at depth 29: 500 cycles. See [the measured state census](TASK2_LATENCY.md). These are **HAILO-reported RTL simulation results**, not FPGA timing; raw logs remain pending.
