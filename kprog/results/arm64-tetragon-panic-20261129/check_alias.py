"""Exercise actual loader map metadata selection without BPF syscalls."""
from pathlib import Path
import datetime
import json
import os
import subprocess
import sys

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
stage = sys.argv[1]
if stage not in ('before', 'before-linked', 'after') or (OUT / ('loader-' + stage + '.json')).exists():
    raise ValueError(stage)
os.sched_setaffinity(0, {16, 18})
command = ['make', '-C', str(OUT), 'map-alias-test']
with (OUT / ('loader-' + stage + '.stdout')).open('wb') as stdout, (OUT / ('loader-' + stage + '.stderr')).open('wb') as stderr:
    result = subprocess.run(command, cwd=ROOT, stdout=stdout, stderr=stderr)
report = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
              revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
              command=command, returncode=result.returncode,
              scope='Actual ordinary loader source and manifest rules, metadata only; no BPF syscalls or guest.')
(OUT / ('loader-' + stage + '.json')).write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report))
raise SystemExit(result.returncode)
