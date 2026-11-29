"""Read policy/output counters in the diagnostic guest, without changing the app."""
from pathlib import Path
import ctypes as C
import datetime
import gzip
import json
import os
import subprocess
import sys
import time
import traceback

OUT = Path(sys.argv[1])
OUT.mkdir(exist_ok=False)
lib = C.CDLL('libbpf.so.1', use_errno=True)
lib.libbpf_num_possible_cpus.restype = C.c_int
lib.bpf_map_get_fd_by_id.argtypes = [C.c_uint]
lib.bpf_map_get_fd_by_id.restype = C.c_int
lib.bpf_map_lookup_elem.argtypes = [C.c_int, C.c_void_p, C.c_void_p]
lib.bpf_map_lookup_elem.restype = C.c_int
cpus = lib.libbpf_num_possible_cpus()
if cpus < 1:
    raise RuntimeError(('Cannot read possible CPU count', cpus))
state = dict(pid=os.getpid(), started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
             status='running', possible_cpus=cpus, snapshots=[])


def save():
    tmp = OUT / 'observer.json.tmp'
    tmp.write_text(json.dumps(state, indent=2) + '\n')
    tmp.replace(OUT / 'observer.json')


def processes():
    agents, workers = [], []
    for p in Path('/proc').iterdir():
        if not p.name.isdigit():
            continue
        try:
            comm = (p / 'comm').read_text().strip()
            if comm.startswith('stress-ng'):
                workers.append(int(p.name))
            if comm != 'tetragon':
                continue
            env = (p / 'environ').read_bytes().split(b'\0')
        except (FileNotFoundError, ProcessLookupError):
            continue
        for field in env:
            if field.startswith(b'BPFREJIT_SHIM_LOG='):
                log = Path(os.fsdecode(field.split(b'=', 1)[1]))
                agents.append(dict(pid=int(p.name), log=str(log),
                                   phase=log.name.removeprefix('tetragon__observer.').removesuffix('.log')))
    return agents, sorted(workers)


def capture(agent, workers, reason):
    directory = OUT / f'snapshot-{len(state["snapshots"]):04d}'
    directory.mkdir()
    row = dict(phase=agent['phase'], agent=agent, reason=reason,
               started_monotonic=time.monotonic(), workers_before=workers,
               path=directory.name, maps=[])
    state['snapshots'].append(row)
    save()
    for kind in ['map', 'prog']:
        # The frozen runtime supplies bpftool; use its existing mount/root namespace.
        command = ['nsenter', '-t', str(agent['pid']), '-m', '--root', '--',
                   '/bin/sh', '-c', 'exec bpftool "$@"', 'policy-observer',
                   '-j', '-f', kind, 'show']
        result = subprocess.run(command, capture_output=True)
        with gzip.open(directory / (kind + '.json.gz'), 'wb') as f:
            f.write(result.stdout)
        (directory / (kind + '.stderr')).write_bytes(result.stderr)
        row[kind + '_command'] = dict(command=command, returncode=result.returncode)
        save()
        if result.returncode:
            raise RuntimeError(('Guest bpftool failed', command, result.returncode))
        records = json.loads(result.stdout)
        if kind != 'map':
            continue
        for mapping in records:
            if mapping['name'] not in ['policy_stats', 'tg_stats_map', 'policy_conf']:
                continue
            ident = mapping['id']
            fd = lib.bpf_map_get_fd_by_id(ident)
            if fd < 0:
                raise OSError(C.get_errno(), f'map {ident} fd')
            try:
                size = mapping['bytes_value']
                if mapping['type'] == 'percpu_array':
                    size = ((size + 7) // 8 * 8) * cpus
                value = C.create_string_buffer(size)
                key = C.c_uint(0)
                if lib.bpf_map_lookup_elem(fd, C.byref(key), value) < 0:
                    raise OSError(C.get_errno(), f'map {ident} lookup')
                with gzip.open(directory / f'map-{ident}.bin.gz', 'wb') as f:
                    f.write(value.raw)
                row['maps'].append(dict(id=ident, name=mapping['name'], bytes=size,
                                        monotonic=time.monotonic()))
            finally:
                os.close(fd)
    _, row['workers_after'] = processes()
    row['ended_monotonic'] = time.monotonic()
    save()


try:
    save()
    previous = None
    last_capture = 0.0
    while True:
        agents, workers = processes()
        if agents:
            # Baseline cleanup may overlap the native startup; their log paths identify phases.
            agent = sorted(agents, key=lambda a: a['phase'] == 'post_rejit')[-1]
            state['run'] = str(Path(agent['log']).parents[2])
            state['agents'] = agents
            current = (agent['phase'], bool(workers))
            if current != previous or (workers and time.monotonic() - last_capture >= 2):
                capture(agent, workers, 'transition' if current != previous else 'workers')
                last_capture = time.monotonic()
                previous = current
        if 'run' in state:
            app = Path(state['run']) / 'details/apps/tetragon__observer.json'
            if app.exists():
                state.update(status='complete', app_status=json.loads(app.read_text())['status'])
                break
        time.sleep(0.2)
except Exception:
    state.update(status='failed', exception=traceback.format_exc())
    raise
finally:
    state['ended_utc'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    save()
