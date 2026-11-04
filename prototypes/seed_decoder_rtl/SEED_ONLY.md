# Seed-only RTL adapter

`iam_seed_decoder120.sv` is a small interface adapter for the one-edit-per-lane core in `iam_seed_decoder120_inject.sv`. All injection inputs are tied inactive, preserving a seed-only comparison target without duplicating the arithmetic engine. There is no independent 120-word payload memory.

Functional testbench: `tb/tb_iam_seed_decoder120.sv`. Both seed-only and injection testbenches are **authored but not run through an HDL simulator** by ChatGPT. Python golden-integer model tests have passed; see `../seed_decoder_120/test_results.json` and `python/injection_results.json`.

From `prototypes/seed_decoder_rtl`:

```bash
sudo verilator --binary --timing -Wno-WIDTH --top-module tb_iam_seed_decoder120 --Mdir build/vbase rtl/iam_seed_decoder120_inject.sv rtl/iam_seed_decoder120.sv tb/tb_iam_seed_decoder120.sv
sudo ./build/vbase/Vtb_iam_seed_decoder120
```

Keep `rom/node_to_linear.hex` in the working directory. A successful RTL run and synthesis are required before claiming silicon implementation, area, throughput or power.
