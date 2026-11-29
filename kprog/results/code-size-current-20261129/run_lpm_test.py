"""Retain a detached diagnostic Make job's exact outcome."""
from pathlib import Path
import datetime
import json
import os
import subprocess
import sys

here = Path(__file__).resolve().parent
stage, target = sys.argv[1:]
control = here / (stage + '-controller.json')
command = ['make', '-C', str(here), target, 'STAGE=' + stage]
stamp = lambda: datetime.datetime.now(datetime.timezone.utc).isoformat()
record = dict(pid=os.getpid(), status='running', command=command, started_utc=stamp(),
    source_revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=here, text=True).strip())
with (here / (stage + '.log')).open('xb') as log:
    child = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT)
    record['make_pid'] = child.pid
    control.write_text(json.dumps(record, indent=2) + '\n')
    record['returncode'] = child.wait()
record.update(status='passed' if record['returncode'] == 0 else 'failed', ended_utc=stamp())
control.write_text(json.dumps(record, indent=2) + '\n')
raise SystemExit(record['returncode'])
