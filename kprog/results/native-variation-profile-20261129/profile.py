"""One frozen Tetragon check with external guest-mode PMU and actual-work snapshots."""
from pathlib import Path
import datetime
import fcntl
import json
import os
import shlex
import signal
import subprocess
import sys
import time
import traceback

ROOT = Path('/workspaces/repository')
HERE = Path(__file__).resolve().parent
TOKEN = sys.argv[1] if len(sys.argv) == 2 else 'tetragon-once'
OUT = HERE / TOKEN
RAW = Path('/workspaces/kprog-raw/perf/native-variation-20261129') / TOKEN
LOCKS = Path('/workspaces/.agent-state/kprog-lanes/locks')
PERF = Path('/workspaces/.agent-state/kprog-ck/perf-tool/perf')
EXPECTED = 'sha256:b26e1128bcd402acd18d63946be5e76a02458ba9950b5febe26d7bf30f1e12d2'
ENTRY = ROOT / 'kprog/perf/one-image/Makefile'
PORT = '65062'


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def image():
    return subprocess.check_output(['docker', 'image', 'inspect', '--format', '{{.Id}}',
                                    'bpf-benchmark/kprog:current'], text=True).strip()


def main():
    os.sched_setaffinity(0, {19})
    OUT.mkdir(exist_ok=False)
    RAW.mkdir(parents=True, exist_ok=False)
    record = dict(pid=os.getpid(), started_utc=now(), status='running', phase='resources',
        source_revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
        expected_image=EXPECTED, raw=str(RAW),
        scope='One frozen check/default1x10s/stats-on/8vCPU64G; CPU16-19,imageSH,batchEX, no timinglock. External guest PMU and actual-stress read-only capture; diagnostic, not official timing. No settings, flags, kernel, image or app changes.')
    perf = guest = observer = None
    streams = []
    lock_files = []

    def save():
        (OUT / 'controller.json').write_text(json.dumps(record, indent=2) + '\n')

    try:
        save()
        image_lock = (LOCKS / 'image').open('a')
        lock_files.append(image_lock)
        batch = (LOCKS / 'batch').open('a')
        lock_files.append(batch)
        fcntl.flock(image_lock, fcntl.LOCK_SH)
        fcntl.flock(batch, fcntl.LOCK_EX)
        if image() != EXPECTED:
            raise RuntimeError('Current image changed before profile: ' + image())
        record['image'] = image()
        record['host_clock'] = dict(realtime=time.time(), monotonic=time.monotonic())
        record['phase'] = 'profile'
        previous = {p.name for p in (ROOT / 'corpus/results').iterdir()}
        perf_command = [str(PERF), 'kvm', '--guest', 'record', '-g', '-a', '-C', '16-19',
                        '-e', 'cpu_atom/cycles/', '-F', '1999', '-o', str(RAW / 'host-perf.data')]
        record['perf_command'] = perf_command
        stream = (RAW / 'perf.log').open('wb')
        streams.append(stream)
        perf = subprocess.Popen(perf_command, stdin=subprocess.DEVNULL,
                                stdout=stream, stderr=subprocess.STDOUT)
        record['perf_pid'] = perf.pid
        save()
        time.sleep(0.5)
        if perf.poll() is not None:
            raise RuntimeError('PMU recorder exited before guest: ' + str(perf.returncode))
        command = ['make', '-f', str(ENTRY), 'check', 'ORDER=tetragon/observer',
                   'CPUS=16-19', 'LOGS=' + str(OUT / 'logs'),
                   'VNG_FLAGS=--console ' + PORT + ' --verbose']
        record['command'] = command
        stream = (OUT / 'check.log').open('wb')
        streams.append(stream)
        guest = subprocess.Popen(command, cwd=ROOT, stdin=subprocess.DEVNULL,
                                 stdout=stream, stderr=subprocess.STDOUT)
        record['make_pid'] = guest.pid
        heartbeat = time.monotonic()
        save()
        while guest.poll() is None:
            if observer is None:
                candidates = [p for p in (ROOT / 'corpus/results').iterdir()
                              if p.name not in previous and
                              (p / 'details/shim-logs/tetragon__observer.baseline.log').exists()]
                if len(candidates) > 1:
                    raise RuntimeError('Multiple new Tetragon cases: ' + str(candidates))
                if candidates:
                    run = candidates[0]
                    remote = shlex.join(['python3', str(HERE / 'observe_work.py'), str(run),
                                         str(OUT / 'observations')])
                    args = ['vng', '--console-client', PORT, '--remote-cmd', remote]
                    stream = (OUT / 'observer.log').open('wb')
                    streams.append(stream)
                    observer = subprocess.Popen(args, cwd=ROOT, stdin=subprocess.PIPE,
                                                stdout=stream, stderr=subprocess.STDOUT)
                    record.update(run=str(run), observer_pid=observer.pid, observer_command=args)
                    save()
            if time.monotonic() - heartbeat >= 15:
                record['heartbeat_utc'] = now()
                save()
                heartbeat = time.monotonic()
            time.sleep(0.25)
        record['make_returncode'] = guest.returncode
        record['image_after'] = image()
        record['status'] = 'complete'
    except Exception:
        record.update(status='failed', exception=traceback.format_exc())
    finally:
        # Diagnostic failures never stop the authorized frozen guest.
        if guest is not None and guest.poll() is None:
            record['make_returncode'] = guest.wait()
        if observer is not None:
            if observer.poll() is None:
                observer.terminate()
                record['observer_stopped_after_guest'] = True
            record['observer_returncode'] = observer.wait()
            observer.stdin.close()
        if perf is not None:
            if perf.poll() is None:
                perf.send_signal(signal.SIGINT)
                record['perf_stop_requested'] = 'SIGINT after guest completion'
            record['perf_returncode'] = perf.wait()
        for stream in streams:
            stream.close()
        for lock in reversed(lock_files):
            lock.close()
        record['ended_utc'] = now()
        save()
    expected_perf_exit = record.get('perf_returncode') == 0 or (
        record.get('perf_stop_requested') and record.get('perf_returncode') in (130, -signal.SIGINT))
    observation = OUT / 'observations/observer.json'
    try:
        capture = json.loads(observation.read_text())
        record['capture_status'] = capture['status']
        capture_ok = (capture['status'] == 'complete' and
                      set(capture['phases']) == {'baseline', 'post_rejit'} and
                      all(c['returncode'] == 0 for phase in capture['phases'].values()
                          for c in phase['commands']))
        if not capture_ok:
            record['capture_error'] = capture['exception'] if 'exception' in capture else 'Incomplete phase capture'
    except (OSError, ValueError, KeyError) as error:
        capture_ok = False
        record['capture_error'] = str(error)
    diagnostic_ok = bool(record['status'] == 'complete' and expected_perf_exit and
                         record.get('observer_returncode') == 0 and capture_ok)
    record['diagnostic_complete'] = diagnostic_ok
    save()
    print(json.dumps(record), flush=True)
    return 0 if diagnostic_ok and record.get('make_returncode') == 0 else 1


if __name__ == '__main__':
    raise SystemExit(main())
