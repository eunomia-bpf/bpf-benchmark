"""Capture installed code and maps when the frozen stress worker actually exists."""
from pathlib import Path
import json
import os
import shutil
import subprocess
import sys
import time
import traceback

ROOT = Path('/workspaces/repository')
RUN, OUT = map(Path, sys.argv[1:3])
PHASES = sys.argv[3:] or ['baseline', 'post_rejit']
if not PHASES or not set(PHASES) <= {'baseline', 'post_rejit'}:
    raise ValueError('Expected baseline and/or post_rejit observation phase')
KEY = 'tetragon__observer'
OUT.mkdir(exist_ok=False)
record = dict(pid=os.getpid(), run=str(RUN), phases={}, requested_phases=PHASES,
              scope='Read-only actual-stress snapshots. No app, worker, BPF or map changes.')


def clock():
    return dict(realtime=time.time(), monotonic=time.monotonic())


def save():
    temporary = OUT / 'observer.json.tmp'
    temporary.write_text(json.dumps(record, indent=2) + '\n')
    os.replace(temporary, OUT / 'observer.json')


def stress_pids():
    result = []
    for entry in Path('/proc').iterdir():
        if not entry.name.isdigit():
            continue
        try:
            name = (entry / 'comm').read_text().strip()
        except (FileNotFoundError, ProcessLookupError):
            continue
        if name.startswith('stress-ng'):
            result.append(int(entry.name))
    return sorted(result)


def command(args, log):
    before = clock()
    with log.open('wb') as stream:
        proc = subprocess.run(args, stdin=subprocess.DEVNULL, stdout=stream,
                              stderr=subprocess.STDOUT)
    return dict(command=args, returncode=proc.returncode, started=before,
                ended=clock(), log=str(log.relative_to(OUT)))


def snapshot(phase, pids):
    directory = OUT / phase
    directory.mkdir()
    row = dict(started=clock(), stress_pids=pids, commands=[], cache=[])
    record['phases'][phase] = row
    save()
    (directory / 'kallsyms.txt').write_text(Path('/proc/kallsyms').read_text())
    (directory / 'cpu-stat.txt').write_text(Path('/proc/stat').read_text())
    # Capture code before the potentially slower map census or cache copy.
    dump = ROOT / 'kprog/results/native-ebpf-alignment-20261128/current-six-app-check/dump_all.py'
    row['commands'].append(command(['python3', str(dump), '', str(directory / 'progs')],
                                   directory / 'progs.log'))
    save()
    maps = ROOT / 'kprog/results/x86-otel-perf-20261127/observe_otel_maps.py'
    row['commands'].append(command(['python3', str(maps), str(directory / 'maps'), 'all-maps'],
                                   directory / 'maps.log'))
    save()
    containers = subprocess.check_output(['docker', 'ps', '-q'], text=True).split()
    for container in containers:
        pid = int(subprocess.check_output(['docker', 'inspect', '-f', '{{.State.Pid}}',
                                           container], text=True).strip())
        source = Path('/proc') / str(pid) / 'root/tmp/native_kernel_link_cache'
        cache = dict(container=container, pid=pid, source_exists=source.exists())
        row['cache'].append(cache)
        if source.exists():
            target = directory / 'linkcache' / container
            shutil.copytree(source, target, symlinks=True)
            cache['files'] = sum(p.is_file() for p in target.rglob('*'))
        save()
    row.update(ended=clock(), stress_pids_after=stress_pids())
    save()


try:
    record['started'] = clock()
    save()
    while not set(PHASES) <= set(record['phases']):
        pids = stress_pids()
        if pids:
            # The frozen two-start lifecycle creates the native log only after
            # baseline teardown. Avoid reading a concurrently appended file over
            # virtiofs; its presence plus actual workers identifies the phase.
            native_log = RUN / 'details/shim-logs' / (KEY + '.post_rejit.log')
            phase = 'post_rejit' if native_log.exists() else 'baseline'
            log = RUN / 'details/shim-logs' / (KEY + '.' + phase + '.log')
            if phase in PHASES and phase not in record['phases'] and log.exists():
                snapshot(phase, pids)
        time.sleep(0.1)
    record['status'] = 'complete'
except Exception:
    record.update(status='failed', exception=traceback.format_exc())
finally:
    record['ended'] = clock()
    save()
if record.get('status') != 'complete':
    raise SystemExit(1)
if any(c['returncode'] for p in record['phases'].values() for c in p['commands']):
    raise SystemExit(1)
