# M0: prime-counting benchmark on canonical 120-node virtual carrier

**Status: software-only, exact prime counts verified. NOT a Fibonacci-driven prime tester, RTL simulation or FPGA/energy benchmark.**

This first integration test routes each successive 120-candidate window into the four canonical 30-position loops, using the 120-node physical-order permutation in `carrier_node_of.hex`. At each slot the virtual ring's 30-phase selects the 8 spoke residues coprime to {2,3,5}. Software-carried counters/modulo filter 7,11,13, and an exact trial-division step checks survivors using primes 17..sqrt(n). An *independent* Eratosthenes sieve checks every reported prime, not just the count. Exceptions 2,3,5 are included.

The Fibonacci registered-seed/difference-tree decoder is **not used for primality**. The canonical 120-node map is a software permutation, not actual chiral ticks, and modulo for 7,11,13 is ordinary integer arithmetic.

## Reproduce

From repository root:

```bash
sudo python3 benchmarks/prime_carrier_m0/prime_carrier_benchmark.py --repeats 3
```

Python standard library only. Exact counts below 10k, 100k and 1M are 1,229, 9,592 and 78,498. `results.json` is one host's measurement snapshot; timings will change. The code overwrites the results file when run.

## Results and interpretation

On the original test machine the measured carrier-mapped pipeline processed approximately **2.14M, 1.46M, 0.88M candidates/s** respectively, vs **32.4M, 35.3M, 35.3M candidates/s** for the bytearray sieve. It was slower in software. Neither algorithm runs on the KV260 here. See detailed JSON for samples, filtration counts and carrier ROM SHA256.

A count of *candidate integers processed* is not a rate of confirmed primes, candidates per joule or hardware architecture speedup. The two Python algorithms have different computational cost and are not a fair performance comparison of fabrics.

## Next benchmarks

Build a real clocked 120-node native wheel-30 sieve/filter block and integrate it with the registered Fibonacci seed bank; then run independent exact prime-list checks, faults/integrity modes, HDL simulation and matched-configuration KV260 synthesis/timing/energy measurements. Compare against the older Prime Framework sieve72 silicon data only when clock, width, workloads, filter strength, integrity mode and external pre/postprocessing are controlled. Actual FFT/Fibonacci arithmetic is not yet implicated in reducing prime-testing work.
