# IAM native Fibonacci + chiral state RTL prototype

Adds `rtl/iam_fib_chiral_top.sv` integrating the repository's existing `golden_tick` on **two persistent golden-quaternion state words**, along with exact forward/reverse Fibonacci pair transitions. No Vivado required to verify functionality with an HDL simulator.

## Ports and operation

* `op=0`: hold
* `op=1`: load A/B inputs with independently specified dyadic scales
* `op=2`: forward Fibonacci `(A,B) -> (B,A+B)`
* `op=3`: reverse Fibonacci `(A,B) -> (B-A,A)`
* `op=4`: geometric transport `(A,B) -> (C(A),C(B))`
* `op=5`: Fibonacci, then geometric transport in one registered transition

`fault` pulses and the state is retained on detected Fibonacci add/scale overflow or detected `golden_tick` overflow. `W=32` matches the core's standard width. The existing project dependencies are `rtl/golden_tick.sv`, `rtl/golden_qmul.sv`, `rtl/golden_mul.sv`, `rtl/golden_add.sv`, `rtl/golden_norm_full.sv`, and `rtl/golden_norm.sv`.

## Integration in repository

Copy `rtl/iam_fib_chiral_top.sv` and `rtl/golden_fib_pair.sv` into your project's `rtl/` directory and copy `tb/tb_iam_fib_chiral_top.sv` into `tb/`. Run from the repository root:

```bash
sudo verilator --binary --timing --top-module tb_iam_fib_chiral_top -Wno-WIDTH -Wno-UNOPTFLAT -y rtl --Mdir /tmp/iam_fib_build -o iam_fib tb/tb_iam_fib_chiral_top.sv rtl/iam_fib_chiral_top.sv rtl/golden_tick.sv
sudo /tmp/iam_fib_build/iam_fib
```

## Evidence and limits

The included `python/rtl_transition_model_test.py` tests the combinational algorithm and width limits against exact golden-quaternion arithmetic, **not Verilog execution**. The SystemVerilog testbench is provided but **was not run in this environment** because Verilator/Icarus/Vivado are not installed. Therefore **no claim of RTL PASS or silicon functionality is made**. The prototype is a sequential golden pair register bank and a native update operator, **not a demonstrated 120-node distributed network**, nor an independent memory capacity increase. `golden_tick` may normalize its outputs to different scales; this design aligns them before Fibonacci addition. Unbounded Fibonacci growth will eventually exceed finite-width coefficients. Performance, formal exhaustive overflow proof, and FPGA utilization remain open.
