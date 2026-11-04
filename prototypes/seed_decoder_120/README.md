# Registered golden-seed tree decoder — 120-node proof of concept

**Status: exact Python model tested; no SystemVerilog, logic synthesis, or FPGA measurement.**

This prototype extends the four-loop carrier-native Fibonacci design. It does **not** store 120 derived quaternions. It stores two arbitrary Z[φ] quaternion seeds per loop, four initial-index offsets, and optional sparse edit records. It uses the canonical carrier_node_of.hex and carrier_tick.hex from prototypes/carrier_native_120/rom to map any node ID to (lane, position).

## Mathematics

For seeds A, B and index offset o, the value at position i is:

    Q(i) = F_(o+i-1) A + F_(o+i) B

The finite forward-difference tree has:

    Δ^k Q(i) = Q(i-k)    for 0 <= k < 30-i.

The output of tree_fast(node,depth) is therefore a registered, directly addressed tree cell rather than a stored tree. It computes Fibonacci coefficients using fast doubling and combines two seeds. tree(node,depth) independently computes the binomial forward difference as an oracle.

For a point edit at index j, the tree correction is (-1)^(k-(j-i)) binom(k,j-i) delta when i<=j<=i+k. For propagated edits, the value correction at i>=j is F_(i-j+1) delta. Sparse edits incur independent storage cost.

## Movable correlation

correlate(anchor_node,target_node,depth) returns an exact signed golden dot product of reconstructed payload quaternions and its golden-field square. The anchor can be any of the 120 nodes.

**Important:** this is payload-to-payload signed correlation in the mathematical model. It is NOT a physical reference-versus-injected top, and neither output is the existing magnitude_cpu five-category static-vertex classifier. Squaring loses global sign information.

## Reproduce

From repository root:

    sudo python3 prototypes/seed_decoder_120/test_decoder.py

The deterministic test compares the fast decoder to an independently materialized recurrence oracle and binomial-difference oracle. It verifies 148,800 difference-tree cells, 9,600 node reads, 800 signed correlation queries, 320 point-edit cases, 320 propagated-edit cases, 320 finite-boundary rejections, 80 antipodal sign checks, and one overflow rejection, with no failed assertions. See test_results.json. No HDL simulation or synthesis has occurred.

## Information accounting

For 32-bit golden coefficients, 4 lanes x 2 seeds x 8 coefficients = 2,048 seed bits. Four 5-bit initial-index offsets add 20 bits, totaling 2,068 bits before metadata, correction records, datapath, and routing. Each edit needs at least 5 position bits + 256 coefficient bits + 1 kind bit = 262 bits, excluding valid flags and organization. This compresses recurrence-constrained data, NOT arbitrary independent values.

A direct arbitrary-node read performs finite arithmetic. It is not zero-latency or free. Worst-case seed/offset values may overflow fixed FPGA widths; checked_read rejects overflow rather than silently wrapping.

## Next RTL deliverable

Implement a clocked seed bank, a 120-entry node-to-(lane,pos) decode ROM, exact coefficient Fibonacci calculation with explicit latency and overflow detection, registered output, optional sparse edit table, and multiplexed movable signed-dot correlation. Measure cycles/query and FF/LUT/DSP/BRAM versus the materialized 120-quaternion design at equal workload and throughput.
