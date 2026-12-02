from pathlib import Path
import runpy, subprocess
subprocess.run(['patch', '--batch', '--forward', '-p1', '-i',
    'kprog/results/verify-fix-20261202/vfsmall17/scalar-lifetime/applied.patch'], check=True)
runpy.run_path('kprog/results/verify-fix-20261202/vfscalar10/push-edit.py')
