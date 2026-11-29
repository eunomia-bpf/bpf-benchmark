"""Frozen Tetragon-only functional check with an independent read-only observer."""
from pathlib import Path
import datetime
import fcntl
import json
import os
import shlex
import subprocess
import sys
import time
import traceback

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
OUT = HERE / (sys.argv[1] if len(sys.argv) > 1 else 'live-check')
OUT.mkdir(exist_ok=False)
PORT = 65063
os.sched_setaffinity(0, {16, 18})
state = dict(pid=os.getpid(), status='running',
             started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())


def save():
    (OUT / 'controller.json').write_text(json.dumps(state, indent=2) + '\n')


def image():
    return subprocess.check_output(['docker', 'image', 'inspect', '--format', '{{.Id}}',
                                    'bpf-benchmark/kprog:current'], text=True).strip()


def guest_started():
    # The virtme console uses guest vsock CID, not a host TCP listener.
    return any('"event": "app_start"' in path.read_text()
               for path in (OUT / 'logs').glob('*check-tetragon_observer.log'))


def cid_in_use():
    for path in Path('/proc').iterdir():
        if not path.name.isdigit():
            continue
        try:
            arguments = (path / 'cmdline').read_bytes().split(b'\0')
        except (FileNotFoundError, ProcessLookupError):
            continue
        if any(f'guest-cid={PORT}'.encode() in arg.split(b',') for arg in arguments):
            return True
    return False


job = client = None
held_image_fd = None
try:
    save()
    if cid_in_use():
        raise RuntimeError('Diagnostic console vsock CID is already in use')
    with open('/workspaces/.agent-state/kprog-lanes/locks/image', 'a') as lock:
        fcntl.flock(lock, fcntl.LOCK_SH)
        # Keep the same lock alive through exceptional cleanup until the guest exits.
        held_image_fd = os.dup(lock.fileno())
        state['image'] = image()
        if not state['image'].startswith('sha256:4ac11a36f634'):
            raise RuntimeError('Expected the unchanged checked image')
        command = ['make', '-f', str(ROOT / 'kprog/perf/one-image/Makefile'), 'check',
                   'ORDER=tetragon/observer', 'CPUS=8-15',
                   'STATE=/var/tmp/kprog-tmp/perf/tetragon-policy-20261129',
                   'LOGS=' + str(OUT / 'logs'),
                   f'VNG_FLAGS=--console {PORT} --verbose']
        state.update(command=command, source_revision=subprocess.check_output(
            ['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
            scope='Frozen Tetragon subset/1x10s/stats-on/8vCPU64G; guest CPUs8-15, '
            'imageSH, no timing/batch lock. Dedicated temporary runtime STATE avoids '
            'the coordinator rotate state. Read-only policy/error-map observations only.')
        # Recursive make -n still executes recipes containing $(MAKE). Keep its
        # logging loop separate from the actual case ledger.
        dry_logs = OUT / 'dry-run-logs'
        dry_logs.mkdir()
        dry_command = [arg if not arg.startswith('LOGS=') else 'LOGS=' + str(dry_logs)
                       for arg in command]
        with (OUT / 'dry-run.log').open('wb') as f:
            result = subprocess.run(dry_command[:1] + ['-n'] + dry_command[1:], cwd=ROOT,
                                    stdout=f, stderr=subprocess.STDOUT)
        state['dry_run_returncode'] = result.returncode
        save()
        if result.returncode:
            raise RuntimeError('Frozen functional check dry run failed')
        with (OUT / 'check.log').open('wb') as log, (OUT / 'observer.log').open('wb') as obslog:
            job = subprocess.Popen(command, cwd=ROOT, stdin=subprocess.DEVNULL,
                                   stdout=log, stderr=subprocess.STDOUT)
            heartbeat = 0.0
            while job.poll() is None:
                if client is None and guest_started():
                    remote = shlex.join(['python3', str(HERE / 'observe_live.py'),
                                         str(OUT / 'observations')])
                    request = ['vng', '--console-client', str(PORT), '--remote-cmd', remote]
                    client = subprocess.Popen(request, cwd=ROOT, stdin=subprocess.PIPE,
                                              stdout=obslog, stderr=subprocess.STDOUT)
                    state.update(observer_pid=client.pid, observer_command=request)
                if time.monotonic() - heartbeat >= 15:
                    state['heartbeat_utc'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
                    if client is not None:
                        state['observer_returncode'] = client.poll()
                    save()
                    heartbeat = time.monotonic()
                time.sleep(0.25)
            state['make_returncode'] = job.returncode
            if client is not None:
                if client.poll() is None:
                    client.terminate()
                    state['observer_terminated_after_check'] = True
                state['observer_returncode'] = client.wait()
                client.stdin.close()
        state.update(image_after=image(), status='complete')
except Exception:
    state.update(status='failed', exception=traceback.format_exc())
finally:
    if job is not None and job.poll() is None:
        # Failure of the external observer never interrupts the frozen app check.
        state['make_returncode'] = job.wait()
    if client is not None:
        if client.poll() is None:
            client.terminate()
            state['observer_terminated_after_check'] = True
        state['observer_returncode'] = client.wait()
        if not client.stdin.closed:
            client.stdin.close()
    if held_image_fd is not None:
        os.close(held_image_fd)
    state['ended_utc'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    save()
raise SystemExit(0 if state['status'] == 'complete' and state.get('make_returncode') == 0 else 1)
