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
windows = {}
for phase in {s['phase'] for s in state['snapshots']}:
    log = Path(state['run']) / f'details/shim-logs/tetragon__observer.{phase}.log'
    events = re.findall(r'^\[([\d.]+) [^]]+\] socket: cmd=(measure_start|measure_finish) ',
                        log.read_text(), re.M)
    windows[phase] = {kind: [float(t) for t, event in events if event == kind]
                      for kind in ['measure_start', 'measure_finish']}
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
    window = windows[capture['phase']]
    row['within_shim_measurement_commands'] = bool(
        window['measure_start'] and window['measure_finish'] and
        min(window['measure_start']) <= row['start'] <= row['end'] <= max(window['measure_finish']))
    row['measured_workers_observed'] = bool(row['within_shim_measurement_commands'] and
                                           row['workers_before'] and row['workers_after'])
    for record in capture['maps']:
        ident = record['id']
        metadata = by_id[ident]
        raw = gzip.decompress((directory / f'map-{ident}.bin.gz').read_bytes())
        if record['name'] == 'policy_stats':
            counters = struct.unpack('<' + str(len(actions)) + 'Q', raw)
            pins = metadata['pinned']
            names = {Path(pin).parent.name for pin in pins}
            if len(names) > 1:
                raise RuntimeError(('Conflicting policy pins', pins))
            linked = []
            for program in programs:
                if ident not in program.get('map_ids', []):
                    continue
                configs = sorted({pin for mid in program['map_ids']
                                  if mid in by_id and by_id[mid]['name'] == 'config_map'
                                  for pin in by_id[mid]['pinned']})
                linked.append(dict(id=program['id'], name=program['name'],
                                   config_pins=configs))
            row['policies'].append(dict(name=names.pop() if names else None,
                                        map_id=ident, pins=pins,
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

# Maps can be observed before they are pinned during startup. Later samples of
# the same kernel map ID can supply that identity; never guess from load order.
known_names = {p['map_id']: p['name'] for s in snapshots for p in s['policies']
               if p['name'] is not None}
for snapshot in snapshots:
    for policy in snapshot['policies']:
        if policy['name'] is None:
            policy['name'] = known_names.get(policy['map_id'])

phases = {}
for phase in sorted({s['phase'] for s in snapshots}):
    rows = [s for s in snapshots if s['phase'] == phase]
    policies, failures = {}, {}
    for row in rows:
        for policy in row['policies']:
            policies.setdefault((policy['name'], policy['map_id']), []).append(policy)
        for mapping in row['output_errors']:
            failures.setdefault(mapping['map_id'], []).append(mapping)
    error_deltas = []
    for ident, samples in sorted(failures.items()):
        categories = {(v['operation'], v['error']) for s in samples for v in s['counts']}
        for op, err in sorted(categories):
            observations = []
            for sample in samples:
                # Missing sparse entries are zero in the fully captured raw matrix.
                counts = {(v['operation'], v['error']): v['count'] for v in sample['counts']}
                observations.append(dict(time=sample['time'], count=counts.get((op, err), 0)))
            error_deltas.append(dict(map_id=ident, operation=op, error=err,
                observations=len(observations), first=observations[0], last=observations[-1],
                delta=observations[-1]['count'] - observations[0]['count']
                if len(observations) > 1 else None))
    phases[phase] = dict(
        observed_policy_deltas=[dict(name=name, map_id=ident, observations=len(values),
            first_time=values[0]['time'], last_time=values[-1]['time'],
            deltas={action: values[-1]['counters'][action] - values[0]['counters'][action]
                    for action in actions} if len(values) > 1 else None)
            for (name, ident), values in sorted(policies.items(), key=lambda p: (str(p[0][0]), p[0][1]))],
        observed_error_deltas=error_deltas)
    measured = {}
    for row in rows:
        if row['measured_workers_observed']:
            for policy in row['policies']:
                measured.setdefault((policy['name'], policy['map_id']), []).append(policy)
    phases[phase]['measured_worker_policy_deltas'] = [dict(
        name=name, map_id=ident, observations=len(values),
        first_time=values[0]['time'], last_time=values[-1]['time'],
        deltas={action: values[-1]['counters'][action] - values[0]['counters'][action]
                for action in actions} if len(values) > 1 else None)
        for (name, ident), values in sorted(measured.items(), key=lambda p: (str(p[0][0]), p[0][1]))]
    measured_errors = []
    for category in error_deltas:
        observations = []
        for row in rows:
            if not row['measured_workers_observed']:
                continue
            for mapping in row['output_errors']:
                if mapping['map_id'] != category['map_id']:
                    continue
                counts = {(v['operation'], v['error']): v['count'] for v in mapping['counts']}
                observations.append(dict(time=mapping['time'], count=counts.get(
                    (category['operation'], category['error']), 0)))
        measured_errors.append(dict(map_id=category['map_id'], operation=category['operation'],
            error=category['error'], observations=observations,
            delta=observations[-1]['count'] - observations[0]['count']
            if len(observations) > 1 else None))
    phases[phase]['measured_worker_error_deltas'] = measured_errors
result = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
              observer=str(source / 'observer.json'), observer_status=state['status'],
              actions=actions, error_indices=errors, measurement_commands=windows,
              snapshots=snapshots, phases=phases,
              scope='Per-policy identity comes from kernel bpffs pin paths; hook associations '
              'come from program map IDs and pinned config_map paths. Counter differences '
              'use matching map IDs and actual per-map sample times, not sums across startup '
              'map sets. Send errors are per-CPU values summed by operation/error; zero '
              'entries remain in full raw captures. Deltas are observed intervals and need '
              'not equal full worker windows. Shim command intervals may include blocking '
              'before actual workers start. measured_worker_policy_deltas require workers '
              'before/after each capture inside those intervals, excluding the frozen '
              'warmup. Missing phases are not parity evidence.')
destination.write_text(json.dumps(result, indent=2) + '\n')
for phase, data in phases.items():
    print(phase, [(p['name'], p['deltas']['POLICY_POST'] if p['deltas'] else None)
                  for p in data['measured_worker_policy_deltas']])
    print('output errors', [(e['operation'], e['error'], e['delta'])
                             for e in data['measured_worker_error_deltas']])
