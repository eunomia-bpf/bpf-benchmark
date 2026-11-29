"""Decode archived or closed read-only policy captures, preserving each map identity."""
from pathlib import Path
import datetime
import gzip
import json
import re
import struct
import sys

ROOT = Path(__file__).resolve().parents[3]
source, destination = map(Path, sys.argv[1:])
if destination.exists():
    raise RuntimeError('Review destination already exists')
state = json.loads((source / 'observer.json').read_text())
actions = {name: int(index) for name, index in re.findall(
    r'^\s*(POLICY_[A-Z_]+)\s*=\s*(\d+)',
    (ROOT / 'vendor/bpf/tetragon/bpf/lib/policy_stats.h').read_text(), re.M)}
errors = {int(index): name for name, index in re.findall(
    r'^#define SENT_FAILED_(\w+)\s+(\d+)',
    (ROOT / 'vendor/bpf/tetragon/bpf/lib/process.h').read_text(), re.M)
          if name != 'MAX'}
operations = {int(index): name for name, index in re.findall(
    r'^\s*(MSG_OP_\w+)\s*=\s*(\d+)',
    (ROOT / 'vendor/bpf/tetragon/bpf/lib/msg_types.h').read_text(), re.M)}
snapshots = []
for capture in state['snapshots']:
    if 'ended_monotonic' not in capture:
        raise RuntimeError(('Capture is not closed', capture['path']))
    directory = source / capture['path']
    maps = json.loads(gzip.decompress((directory / 'map.json.gz').read_bytes()))
    programs = json.loads(gzip.decompress((directory / 'prog.json.gz').read_bytes()))
    by_id = {m['id']: m for m in maps}
    row = dict(path=capture['path'], phase=capture['phase'],
               start=capture['started_monotonic'], end=capture['ended_monotonic'],
               workers_before=capture['workers_before'], workers_after=capture['workers_after'],
               policies=[], output_errors=[])
    for record in capture['maps']:
        ident = record['id']
        metadata = by_id[ident]
        raw = gzip.decompress((directory / f'map-{ident}.bin.gz').read_bytes())
        if record['name'] == 'policy_stats':
            counters = struct.unpack('<' + str(len(actions)) + 'Q', raw)
            pins = metadata['pinned']
            names = {Path(pin).parent.name for pin in pins}
            if len(names) != 1:
                raise RuntimeError(('Ambiguous policy pin', pins))
            linked = []
            for program in programs:
                if ident not in program.get('map_ids', []):
                    continue
                configs = sorted({pin for mid in program['map_ids']
                                  if mid in by_id and by_id[mid]['name'] == 'config_map'
                                  for pin in by_id[mid]['pinned']})
                linked.append(dict(id=program['id'], name=program['name'],
                                   config_pins=configs))
            row['policies'].append(dict(name=names.pop(), map_id=ident, pins=pins,
                                        time=record['monotonic'], programs=linked,
                                        counters={name: counters[index]
                                                  for name, index in actions.items()}))
        elif record['name'] == 'tg_stats_map':
            count = 256 * len(errors)
            if len(raw) != state['possible_cpus'] * count * 8:
                raise RuntimeError(('Unexpected send-error layout', ident, len(raw)))
            values = struct.unpack('<' + str(len(raw) // 8) + 'Q', raw)
            nonzero = {}
            for i, value in enumerate(values):
                if value:
                    operation, error = (i % count) // len(errors), i % len(errors)
                    nonzero[(operation, error)] = nonzero.get((operation, error), 0) + value
            row['output_errors'].append(dict(map_id=ident, time=record['monotonic'],
                pins=metadata['pinned'], counts=[dict(operation=op,
                    operation_name=operations.get(op), error=errors[err], count=value)
                    for (op, err), value in sorted(nonzero.items())]))
    snapshots.append(row)

phases = {}
for phase in sorted({s['phase'] for s in snapshots}):
    rows = [s for s in snapshots if s['phase'] == phase]
    policies, failures = {}, {}
    for row in rows:
        for policy in row['policies']:
            policies.setdefault((policy['name'], policy['map_id']), []).append(policy)
        for mapping in row['output_errors']:
            for value in mapping['counts']:
                key = (mapping['map_id'], value['operation'], value['error'])
                failures.setdefault(key, []).append(dict(time=mapping['time'], **value))
    phases[phase] = dict(
        observed_policy_deltas=[dict(name=name, map_id=ident, observations=len(values),
            first_time=values[0]['time'], last_time=values[-1]['time'],
            deltas={action: values[-1]['counters'][action] - values[0]['counters'][action]
                    for action in actions} if len(values) > 1 else None)
            for (name, ident), values in sorted(policies.items())],
        observed_error_deltas=[dict(map_id=ident, operation=op, error=err,
            observations=len(values), first=values[0], last=values[-1],
            delta=values[-1]['count'] - values[0]['count'] if len(values) > 1 else None)
            for (ident, op, err), values in sorted(failures.items())])
result = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
              observer=str(source / 'observer.json'), observer_status=state['status'],
              actions=actions, error_indices=errors, snapshots=snapshots, phases=phases,
              scope='Per-policy identity comes from kernel bpffs pin paths; hook associations '
              'come from program map IDs and pinned config_map paths. Counter differences '
              'use matching map IDs and actual per-map sample times, not sums across startup '
              'map sets. Send errors are per-CPU values summed by operation/error; zero '
              'entries remain in full raw captures. Deltas are observed intervals and need '
              'not equal full worker windows. Missing phases are not parity evidence.')
destination.write_text(json.dumps(result, indent=2) + '\n')
for phase, data in phases.items():
    print(phase, [(p['name'], p['deltas']['POLICY_POST'] if p['deltas'] else None)
                  for p in data['observed_policy_deltas']])
    print('output errors', [(e['operation'], e['error'], e['delta'])
                             for e in data['observed_error_deltas']])
