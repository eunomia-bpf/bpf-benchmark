"""Capture the exact hot entry in the existing d295 guest; no second check."""
from pathlib import Path
import datetime
import fcntl
import json
import os
import re
import shlex
import subprocess
import sys
import time
import traceback
import capture_d295 as capture

HERE = Path(__file__).resolve().parent
OUT = HERE/'late-d295-hot'


def main():
    os.sched_setaffinity(0, {16, 18})
    state = dict(pid=os.getpid(), started_utc=capture.now(),
        revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=capture.ROOT, text=True).strip(),
        scope='Read-only exact hot-entry capture in the SAME functional guest2628804, console65062; no second check/image/runtime mutation. The first generic_tracepo installation is an earlier pipeline stage, so retain that capture separately.')
    def save():
        (HERE/'hot-capture-controller.json').write_text(json.dumps(state, indent=2)+'\n')
    try:
        with open('/workspaces/.agent-state/kprog-lanes/locks/image', 'a') as lock:
            fcntl.flock(lock, fcntl.LOCK_SH | fcntl.LOCK_NB)
            state['status'] = 'observing'; save()
            while True:
                parent = json.loads((HERE/'late-d295-controller.json').read_text())
                if parent.get('run'):
                    log = Path(parent['run'])/'details/shim-logs/tetragon__observer.post_rejit.log'
                    lines = log.read_text().splitlines()
                    original = next((x for x in lines if 'native-loader jit-info original' in x and 'tag=d9601a7cf35a5c65' in x), None)
                    native = next((x for x in lines if 'native-loader jit-info native' in x and 'name=generic_tracepo' in x and 'jited_len=13643 ' in x), None)
                    if original and native:
                        fd = re.search(r'\bfd=(\d+)', native)[1]
                        installed = next((x for x in lines if 'native-loader replaced prog=generic_tracepo ' in x and 'native_fd='+fd+' ' in x), None)
                        if installed:
                            state.update(run=parent['run'], original=original, native=native, installed=installed)
                            break
                if parent['status'] != 'running':
                    raise RuntimeError('existing check ended without the exact hot entry')
                time.sleep(0.25)
            command = ['vng', '--console-client', capture.PORT, '--remote-cmd',
                       shlex.join(['python3', str(Path(__file__).resolve()), '--guest'])]
            state.update(status='capturing', command=command); save()
            with (HERE/'hot-capture-console.log').open('xb') as stream:
                client = subprocess.Popen(command, cwd=capture.ROOT, stdin=subprocess.PIPE, stdout=stream, stderr=subprocess.STDOUT)
                state['client_pid'] = client.pid; save()
                state['returncode'] = client.wait(); client.stdin.close()
            state['guest'] = json.loads((OUT/'capture/guest.json').read_text())
            if state['returncode'] or state['guest']['status'] != 'complete':
                raise RuntimeError('exact hot-entry capture failed; raw error retained')
            state['status'] = 'complete'
    except Exception:
        state.update(status='failed', exception=traceback.format_exc())
        raise
    finally:
        state['ended_utc'] = capture.now(); save()
        print(json.dumps(state), flush=True)


if __name__ == '__main__':
    if sys.argv[1:] == ['--guest']:
        OUT.mkdir()
        capture.OUT = OUT
        capture.guest()
    elif not sys.argv[1:]:
        main()
    else:
        raise SystemExit('usage: capture_hot.py [--guest]')
