"""Audit observed tail-map writes and load intervals in the three original timed runs."""
from pathlib import Path
import datetime
import hashlib
import json
import os
import re
import subprocess

HERE = Path(__file__).resolve().parent
STAMP = re.compile(r'^\[([\d.]+) pid=(\d+) tid=(\d+)\] (.*)$')
UPDATE = re.compile(r'^BPF_MAP_UPDATE_ELEM prog_array name=(\S*) map_fd=(\d+) key=(\d+) '
                    r'prog_fd=(\d+) prog_id=(\d+) flags=(\d+) ret=(-?\d+) errno=(\d+)$')


def audit(label, case):
    path = Path(case['log'])
    lines = path.read_text().splitlines()
    installs = {row['native']['id']: row for row in case['installs']}
    updates, arrays, target_info = [], [], []
    pending, loads = {}, {}
    requests = {}
    for number, line in enumerate(lines, 1):
        match = STAMP.match(line)
        if not match:
            continue
        seconds, pid, tid, message = match.groups()
        stamp = dict(line=number, seconds=float(seconds), pid=int(pid), tid=int(tid))
        thread = (int(pid), int(tid))
        if message.startswith('BPF_PROG_LOAD '):
            fields = re.search(r'type=(\d+).*? name=(\S*) insn_cnt=(\d+)', message)
            if not fields:
                raise ValueError(('Unrecognized load header', path, number, message))
            pending[thread] = dict(**stamp, type=int(fields[1]), name=fields[2],
                                   insn_count=int(fields[3]), explicit_feature_probe_skip=False)
        elif message.startswith('native-loader skipped feature probe program '):
            if thread not in pending:
                raise ValueError(('Feature-probe marker without load header', path, number))
            pending[thread]['explicit_feature_probe_skip'] = True
            pending[thread]['feature_probe_line'] = number
        elif message.startswith('  PROG_LOAD -> '):
            result = re.search(r'fd=(-?\d+) errno=(\d+) kernel_prog_id=(\d+)', message)
            if not result:
                raise ValueError(('Unrecognized load result', path, number, message))
            if thread in pending:
                row = pending.pop(thread)
                row.update(result_line=number, result_seconds=float(seconds),
                           fd=int(result[1]), errno=int(result[2]), program_id=int(result[3]))
                if int(result[3]):
                    loads[int(result[3])] = row
        elif message.startswith('BPF_MAP_CREATE type=3 '):
            arrays.append(dict(**stamp, text=line))
        elif message.startswith('native-loader jit-info prog_array-target '):
            target_info.append(dict(**stamp, text=line))
        elif 'cmd=measure_start ' in message:
            requests['start'] = float(seconds)
        elif 'cmd=measure_finish ' in message:
            requests['finish'] = float(seconds)
        if message.startswith('BPF_MAP_UPDATE_ELEM prog_array '):
            parsed = UPDATE.match(message)
            if not parsed:
                raise ValueError(('Unrecognized program-array update', path, number, message))
            name, fd, key, prog_fd, ident, flags, rc, error = parsed.groups()
            updates.append(dict(**stamp, map_name=name, map_fd=int(fd), key=int(key),
                prog_fd=int(prog_fd), target_id=int(ident), flags=int(flags),
                returncode=int(rc), errno=int(error), text=line))
    for row in updates:
        row['target_load'] = loads.get(row['target_id'])
        row['native_install'] = installs.get(row['target_id'])
    if set(requests) != {'start', 'finish'}:
        raise ValueError(('Missing or extra measurement request', path, requests))
    app = json.loads(Path(case['source']).read_text())
    duration = sum(w['duration_s'] for w in app['post_rejit']['workloads'])
    worker = [requests['finish'] - duration, requests['finish']]
    intervals = []
    for row in installs.values():
        match = STAMP.match(lines[row['load_start_line'] - 1])
        if not match:
            raise ValueError(('Missing native-load start stamp', row))
        intervals.append(dict(id=row['native']['id'], original=row['original'],
            start=float(match[1]), native_info=row['native']['seconds'],
            start_line=row['load_start_line'], native_info_line=row['native']['line']))
    def overlaps(window):
        a, b = window
        return [row for row in intervals if row['start'] < b and row['native_info'] >= a]
    return dict(label=label, source=str(path), sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        request_window=[requests['start'], requests['finish']], inferred_worker_window=worker,
        raw_worker_duration=duration, updates=updates, target_jit_info=target_info,
        program_array_create_headers=arrays, native_load_intervals=intervals,
        loads_overlapping_requests=overlaps([requests['start'], requests['finish']]),
        loads_overlapping_inferred_workers=overlaps(worker),
        unfinished_loads=case['unfinished_loads'], load_errors=case['load_errors'],
        last_native_info=max(row['native_info'] for row in intervals))


def main():
    os.sched_setaffinity(0, {16, 18})
    placement = json.loads((HERE / 'placement.json').read_text())
    cases = [audit(label, placement['cases'][label])
             for label in ('x86-4ac', 'x86-d295', 'x86-repeat')]
    report = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
        order='Coordinator17:17Z under todo15:52Z block', cases=cases,
        limits=['All observed updates, failures and unresolved targets retained; no count filter.',
                'The logger emits only updates whose fd metadata already identifies a program array.',
                'No application-tail-state completeness is inferred from missing log entries.',
                'Map fd reuse, unlogged deletions and other writers prevent full state reconstruction.',
                'Load intervals cover syscall entry through native JIT-info, not exact compiler CPU time.',
                'Worker bounds are inferred from total raw durations and finish request; IPC and between-sample gaps remain.',
                'No new guest, source fix, benchmark or image change.'])
    with (HERE / 'tail-update-audit.json').open('x') as stream:
        stream.write(json.dumps(report, indent=2) + '\n')
    for case in cases:
        print(case['label'], 'updates', len(case['updates']), 'arrays', len(case['program_array_create_headers']),
              'request', case['request_window'], 'worker', case['inferred_worker_window'],
              'last_native_info', case['last_native_info'],
              'overlapping_loads', len(case['loads_overlapping_requests']),
              len(case['loads_overlapping_inferred_workers']),
              'unfinished', len(case['unfinished_loads']))
        for row in case['updates']:
            print('target', row['target_id'], 'native', row['native_install'] is not None,
                  'feature_probe', row['target_load']['explicit_feature_probe_skip']
                  if row['target_load'] else None)


if __name__ == '__main__':
    main()
