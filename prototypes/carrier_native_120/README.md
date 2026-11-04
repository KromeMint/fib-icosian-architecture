# Carrier-native 120-node Fibonacci proof-of-concept

**Design distinction:** the earlier 120-node top uses 120 independent Fibonacci A/B stores (and 240 `golden_tick` instances). This design uses the real `carrier_oracle.json` tick ordering to place **one golden quaternion per vertex**, partitioned into **four 30-cell spatial strings**. At each `GENERATE` clock, every active lane computes the next cell from its two predecessor cells. All eight golden coefficients are added in parallel; the dyadic exponent is shared within each lane. This uses no quaternion multipliers.

## How native geometry is used

The ROM `rom/carrier_node_of.hex` is generated from the canonical 120-node permutation and its four Coxeter loops; the Python oracle verifies `TICK[loop[i]] == loop[(i+1)%30]` for every position. An `E` shift along each loop is the existing carrier permutation. The computation is the *spatial recurrence* `E² Q - E Q - Q = 0` on the valid portion of each open string. Validity bits intentionally **prevent the 30-cycle from wrapping** the recurrence tail back to the head. This is the same important mask principle found in `compiler/string_carrier_bridge.py`.

The RTL uses each loop's ROM node address to access two prior terms; it is the structural mapping of `E`, rather than applying `golden_tick` to the entire payload. It **does not** prove that a physical geometric edge performs the addition for free. Four sets of eight W-bit adders, address multiplexers and write control are required.

## Controls

- `op=1`: SEED0 for `lane_sel`, resets this lane's validity, stores `value_in` at cell 0 and `scale_in` as common dyadic exponent.
- `op=2`: SEED1 at cell 1, only when length=1.
- `op=3`: GENERATE one new cell in every eligible lane; overflow stalls only that lane and raises its flag.
- `op=4`: INJECT overwrite an already-valid `cel_sel`, invalidate all later cells in the lane, and rewind length to the injected index+1. For an injection at cell 0, issue SEED1 again before generating.
- `op=0`: HOLD; `read_node` addresses physical node 0..119, returns `read_valid`, golden quaternion value and lane exponent.

The registered-state bit count at W=32 is `120*256 + 120 validity + 4*32 exponent + 4*6 length = 30,992 bits` (not 30,988: actual length counter is six bits). The previous replicated topology stores `69,120` bits. This saves **55.16% of nominal registered bits**, comparing semantically different capacities: four correlated strings vs 120 independent seed pairs. Independent information is constrained by the recurrence and injections. These are RTL declarations, not synthesis FF counts.

## Reproduce

Run the exact oracle from the package root:

```bash
sudo python3 python/build_and_test.py
```

A suitable HDL simulator with SystemVerilog support can run:

```bash
sudo verilator --binary --timing --top-module tb_iam_fib_carrier120_top \
  -Wno-WIDTH --Mdir obj_carrier -o carrier \
  rtl/iam_fib_carrier120_top.sv tb/tb_iam_fib_carrier120_top.sv
sudo ./obj_carrier/carrier
```

The HDL testbench checks all 120 mapped node values and an interior injection. The **HDL testbench has not been run here** because Verilator/Icarus are absent. The Python oracle verifies exactly the permutation, all Fibonacci additions, readouts, insertion/invalidation/regeneration, overflow rejection and no-wrap storage behavior.

## Honest design limitations

1. The implemented payload operation is `Q[n] = Q[n-1] + Q[n-2]`; it is not arbitrary chiral quaternion multiplication. A future shared `golden_tick` path can be interleaved separately.
2. Only uniform dyadic scale within each 30-node lane is supported. Different-scale injection would need scale alignment and explicit overflow handling.
3. The current design supports per-node edits but not 120 **independently evolving** sequences. Its independent unmodified inputs are eight quaternion seeds (2 per loop), not 240 quaternions.
4. Four physical 8-component adders and a 120-word addressable register memory still consume hardware. No claims about LUT, BRAM, frequency, power, or KV260 fit are made.
5. Signed overlaps, movable anchors, magnitude and holonomy comparison are not yet wired into this top.
6. Read is asynchronous and the ROM/variable-index logic might map inefficiently; a synchronous BRAM variant is an important synthesis optimization.
