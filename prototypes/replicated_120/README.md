# IAM Fibonacci–Chiral 120-node experimental RTL

This is a full-width, physically replicated 120-lane **functional prototype**. Each node owns two independently writable golden quaternion values (A and B), each with four exact golden-pair components `(a+b*phi)/2^s`. Every node uses the original repository's `golden_tick` implementation (`C(q)=g5*q*g6`). The global operation clock advances all nodes, not a Python simulation of nodes.

## Files

- `rtl/iam_fib_chiral_top.sv`: prior single-node Fibonacci + golden tick core; retained unchanged.
- `rtl/iam_fib_120_top.sv`: 120-lane replicated register bank, addressed loading and readback, global evolution, per-node error flags.
- `tb/tb_iam_fib_120_top.sv`: simulation test for all 120 independent words, forward and reverse Fibonacci, 30-tick recall, combined evolution, isolated rewrite and address bounds.
- `python/test_distributed_oracle.py`: independently runs exact golden-quaternion algebra using `fractions.Fraction`, tests each node and writes `oracle_results.json`.

## Functional operations

`op=0` HOLD, `op=1` LOAD the addressed lane only, `op=2` global Fibonacci advance, `op=3` global Fibonacci reverse, `op=4` global golden transport, `op=5` global Fibonacci + golden transport. One simultaneous register update per asserted `op` on a rising clock edge. READ is an asynchronous addressed output. `fault_nodes` report per-node rejected operations (a rejected node retains previous state). There is currently **no atomic rollback across all 120 nodes**.

### Build in the original repository

Copy both RTL files into a suitable directory in `KromeMint/icosian-lattice-computer`, then from `silicon/coresident/interferometer/` run:

```bash
sudo verilator --binary --timing --top-module tb_iam_fib_120_top \
  -Wno-WIDTH -Wno-UNOPTFLAT -Wno-TIMESCALEMOD \
  -y ../../../rtl \
  --Mdir obj_fib120 -o fib120 \
  PATH_TO/tb_iam_fib_120_top.sv PATH_TO/iam_fib_120_top.sv \
  PATH_TO/iam_fib_chiral_top.sv ../../../rtl/golden_tick.sv
sudo ./obj_fib120/fib120
```

The original `golden_tick` imports `golden_qmul`, `golden_norm_full`, etc. Verilator resolves them using `-y ../../../rtl` if those RTL dependencies are present in that directory. This command is not yet run on this machine.

## State cost, **before** datapath and routing

At `W=32`, each node stores two 8-coefficient golden quaternions plus two 32-bit denominator scales: `2*(8*32+32)=576 bits`, times 120 = **69,120 bits of registers** (plus control/fault). This design replicates 240 golden-quaternion tick datapaths and will likely be costly. It is an intentionally simple full-parallel reference, **not an area-optimized KV260-ready implementation**. Synthesis and physical fit are unknown.

All 120 stores are physically independent **but the update operation is global**. There is no network-based nearest-neighbor Fibonacci exchange, no movable correlation top, and no claim of more independent storage than register state. The Fibonacci sequence is within each node's A/B pair, not spatially exchanged among nodes. A next topology-native version should compare time-multiplexed shared `golden_tick` versus per-node parallel gates and use the carrier's 4x30 cycles to deliver spatial recurrence.

## Provenance and boundaries

The Python oracle succeeded. That only verifies the exact algebraic intent. We have NOT compiled SystemVerilog in an HDL simulator, measured LUT/FF, established timing, confirmed overflow safety for all inputs, or loaded a KV260 bitstream. The existing `iam_fib_chiral_top` does not guarantee global synchronous rejection when a single lane overflows, and the shared `fault_any` is informational. Preserve these distinctions when presenting results.
