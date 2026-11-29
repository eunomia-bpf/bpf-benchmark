"""Attach the corrected read-only observer to the already running diagnostic VM."""
from pathlib import Path
import datetime
import json
import os
import shlex
import subprocess
import traceback

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
OUT = HERE / 'live-check-2'
DEST = OUT / 'observations-reattach'
STATE = OUT / 'reattach-controller.json'
os.sched_setaffinity(0, {16, 18})
state = dict(pid=os.getpid(), started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
             status='running', output=str(DEST))


def save():
    STATE.write_text(json.dumps(state, indent=2) + '\n')


try:
    save()
    check = json.loads((OUT / 'controller.json').read_text())
    if check['status'] != 'running' or not Path(f'/proc/{check["pid"]}').exists():
        raise RuntimeError('The existing diagnostic guest has already finished')
    if DEST.exists():
        raise RuntimeError('Observer destination already exists')
    remote = shlex.join(['python3', str(HERE / 'observe_live.py'), str(DEST)])
    command = ['vng', '--console-client', '65063', '--remote-cmd', remote]
    state['command'] = command
    with (OUT / 'reattach-observer.log').open('xb') as log:
        process = subprocess.Popen(command, cwd=ROOT, stdin=subprocess.PIPE,
                                   stdout=log, stderr=subprocess.STDOUT)
        state['client_pid'] = process.pid
        save()
        state['transport_returncode'] = process.wait()
        process.stdin.close()
    observer = json.loads((DEST / 'observer.json').read_text())
    state.update(observer_status=observer['status'], snapshots=len(observer['snapshots']))
    if process.returncode or observer['status'] != 'complete':
        raise RuntimeError('Read-only observer did not complete; retain its raw log/state')
    state['status'] = 'complete'
except Exception:
    state.update(status='failed', exception=traceback.format_exc())
finally:
    state['ended_utc'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    save()
raise SystemExit(0 if state['status'] == 'complete' else 1)
