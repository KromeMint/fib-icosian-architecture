# Quaternion product repair — independent source branch

**2026-11-16.** The original `experiments/golden_compute_memory_integrated_test.py` on `main` contained a single incorrect sign in the Hamilton product's j-component:

```text
Before: j = wY - xZ + yW - zX
After:  j = wY - xZ + yW + zX
```

The repair branch is `repair/quaternion-j-and-verification-2026-11-16`, forked from `main` commit `6536931d5d511f302f9171354b29e97882b2ab2c`. The original `main` is intentionally left unchanged pending review/merge.

The experiment now checks basis orientation and associativity for all 64 basis triples *before* performing the 120 golden-quaternion compute, memory retention, and four-reading recovery trials.

**Execution receipt:** GitHub Actions [run 43863534908](https://github.com/KromeMint/fib-icosian-architecture/actions/runs/43863534908) at `b752f531eb70353040470878c07553ac1d20d607` concluded **success**. It executes both:

1. Repaired `experiments/golden_compute_memory_integrated_test.py`.
2. Separate historical `experiments/icosian_compute_memory_joint_test.py` with an independently defined, correctly signed Hamilton product.

The original integrated experiment was not in the default `scripts/run_checks.py` set, including its `--extended` list; its earlier passing claims should not be inferred from that runner. This branch gives it a dedicated, executed CI witness.

**Scope:** exact software model only. Neither this repair nor its regression claims a physical FPGA simulation, area/power advantage, general memory expansion or resolution of untested physical hypotheses. The canonical upstream `icosian-lattice-computer/rtl/golden_qmul.sv` already uses the proper Hamilton j-component and was not modified.
