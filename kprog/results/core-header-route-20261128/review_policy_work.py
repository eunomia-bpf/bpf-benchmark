"""Read Tetragon worker snapshots and source-defined policy POST counters."""
from pathlib import Path
import datetime, json, re, sys

ROOT = Path('/workspaces/repository')
OUT = Path(__file__).resolve().parent
chain, label = sys.argv[1:]
destination = OUT / (label + '.json')
assert not destination.exists(), destination
header = ROOT / 'vendor/bpf/tetragon/bpf/lib/policy_stats.h'
actions = {name: int(value) for name, value in re.findall(
    r'^\s*(POLICY_[A-Z_]+)\s*=\s*(\d+)', header.read_text(), re.M)}
assert sorted(actions.values()) == list(range(len(actions))), actions
post = actions['POLICY_POST']
controller = json.loads((OUT / (chain + '-controller.json')).read_text())
observer = next(o for o in controller['observers'] if o['app'] == 'tetragon/observer')
directory = Path(observer['output'])
observed = json.loads((directory / 'observer.json').read_text())
result = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
              image=controller['image'], source_header=str(header),
              actions=actions, phases={})

for phase, state in observed['phases'].items():
    assert state['start_times'] and state['finish_times'], phase
    window = [min(state['start_times']), max(state['finish_times'])]
    rows = []
    for capture in state.get('snapshots', []):
        path = directory / capture['path'] / 'maps/snapshot.json'
        if not path.exists():
            continue
        data = json.loads(path.read_text())
        uptime = float(data['uptime'])
        row = dict(path=str(path), uptime=uptime,
                   inside_window=window[0] <= uptime <= window[1],
                   stress_pids=data['stress_pids'], maps=[])
        for mapping in data['maps']:
            if mapping['name'] != 'policy_stats':
                continue
            assert mapping['type'] == 2 and mapping['value_size'] == len(actions) * 8
            query = next(q for q in mapping['queries'] if q['key'] == 0)
            assert query['returncode'] == 0, (path, mapping['id'], query)
            raw = bytes.fromhex(query['value'])
            assert len(raw) == mapping['value_size']
            row['maps'].append(dict(id=mapping['id'], post=int.from_bytes(
                raw[post * 8:(post + 1) * 8], 'little')))
        row['recorded_post_total'] = sum(m['post'] for m in row['maps'])
        rows.append(row)
    growth = {}
    for row in sorted(rows, key=lambda r: r['uptime']):
        if row['inside_window']:
            for mapping in row['maps']:
                growth.setdefault(mapping['id'], []).append(
                    dict(uptime=row['uptime'], post=mapping['post']))
    result['phases'][phase] = dict(window=window, rows=rows, within_window_growth=[
        dict(map_id=ident, observations=values,
             growth=values[-1]['post'] - values[0]['post'] if len(values) > 1 else None)
        for ident, values in growth.items()])
result['scope'] = ('Sparse policy snapshots and observed stress PIDs. Map sets can grow '
                   'during startup. Growth uses matching map IDs inside the measurement '
                   'window; later observations remain explicitly outside that window. '
                   'Worker results and native program activity are separate observations.')
destination.write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps({phase: dict(window=p['window'], snapshots=[dict(
    uptime=r['uptime'], inside_window=r['inside_window'], stress_pids=r['stress_pids'],
    policy_maps=len(r['maps']), post=r['recorded_post_total']) for r in p['rows']])
    for phase, p in result['phases'].items()}, indent=2))
