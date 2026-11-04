# Upstream dependency and provenance

Upstream: https://github.com/KromeMint/icosian-lattice-computer

Files consulted during research:

- `rtl/golden_tick.sv` — exact g5/g6 constants and normalized chiral tick.
- `rtl/golden_qmul.sv`, `rtl/golden_mul.sv`, `rtl/golden_add.sv`, `rtl/golden_norm.sv`, `rtl/golden_norm_full.sv` — upstream arithmetic hardware.
- `sim/generated/carrier_oracle.json` — exact tick permutation and four 30-node loops used to build carrier ROMs.
- `compiler/string_carrier_bridge.py` — carrier shift E plus validity masks and golden String Mathematics relationships.
- `silicon/coresident/interferometer/magnitude_cpu.sv` — static reference-node dot and magnitude alphabet.
- `silicon/rtl/fib_doubling_core.sv` — modular fast-doubling implementation; separate from this branch's spatial recurrence.

The ROMs in `prototypes/carrier_native_120/rom/` were generated from the canonical original 120-node tick loop data. The original research scripts and reports are retained rather than silently edited. The upstream commit SHA was **not pinned in these local copies**, so future hardware runs should capture it explicitly. No RTL equivalence claim between the experimental branch and upstream integration is made.
