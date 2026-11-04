#!/usr/bin/env python3
"""Auditable local runner. Existing source tests are not modified."""
from pathlib import Path
import subprocess,sys,json,time
R=Path(__file__).resolve().parents[1]
checks=[
 ('golden coordinate',R/'experiments/golden_fib_coordinate_test.py',45),
 ('native Fibonacci evolution',R/'experiments/iam_native_fibonacci_evolution_test.py',60),
 ('single-pair bounded-width oracle',R/'prototypes/single_pair/python/rtl_transition_model_test.py',60),
 ('replicated-120 oracle',R/'prototypes/replicated_120/python/test_distributed_oracle.py',60),
 ('carrier-native-120 oracle',R/'prototypes/carrier_native_120/python/build_and_test.py',60),
]
if '--extended' in sys.argv:
 checks.extend([('compute+memory',R/'experiments/icosian_compute_memory_joint_test.py',180),('hybrid three-way benchmark',R/'experiments/iam_hybrid_fib_benchmark.py',180),('unknown-time injection',R/'experiments/golden_unknown_injection_recovery.py',180),('signed dual projection',R/'experiments/golden_dual_projection_test.py',180)])
records=[]
for label,path,timeout in checks:
 start=time.monotonic();print(f'RUN {label}',flush=True)
 try:
  p=subprocess.run([sys.executable,str(path)],cwd=str(path.parent),capture_output=True,text=True,timeout=timeout)
  status='PASS' if p.returncode==0 else 'FAIL'
  err=(p.stderr or '')[-2500:];tail=(p.stdout or '')[-1200:]
 except subprocess.TimeoutExpired as ex:
  status='TIMEOUT';err=str(ex);tail=''
 rec=dict(name=label,status=status,seconds=round(time.monotonic()-start,2),stderr_tail=err,stdout_tail=tail)
 records.append(rec);print(f'{status} {label} ({rec["seconds"]}s)',flush=True)
 if status!='PASS':print(err,flush=True)
report={'checks':records,'all_pass':all(x['status']=='PASS' for x in records),'provenance':'Local Python checks; no RTL simulation or silicon measurement.'}
(R/'results/latest_local_check.json').write_text(json.dumps(report,indent=2)+'\n')
print('PASS',sum(x['status']=='PASS' for x in records),'FAIL',sum(x['status']=='FAIL' for x in records),'TIMEOUT',sum(x['status']=='TIMEOUT' for x in records))
sys.exit(0 if report['all_pass'] else 1)
