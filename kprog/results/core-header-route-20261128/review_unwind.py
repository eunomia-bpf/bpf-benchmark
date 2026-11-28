"""Decode actual OTel snapshots using the packaged producer's DWARF layout."""
from pathlib import Path
import ast, collections, datetime, hashlib, json, re, subprocess, sys, tarfile

ROOT = Path('/workspaces/repository')
OUT = Path(__file__).resolve().parent
chain, label = sys.argv[1:]
destination = OUT / (label + '.json')
assert not destination.exists(), destination
reader = ROOT / 'kprog/results/native-ebpf-alignment-20261128/current-six-app-check/collect_closed.py'
function = next(n for n in ast.parse(reader.read_text()).body if isinstance(n, ast.FunctionDef) and n.name == 'layouts_from_object')
namespace = {'json': json}
exec(compile(ast.Module(body=[function], type_ignores=[]), str(reader) + ':layouts_from_object', 'exec'), namespace)
obj = ROOT / 'vendor/build/native-bpf/x86/stage/otelcol-ebpf-profiler/otelcol-ebpf-profiler.native.o'
digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
archive = OUT / 'producer-regeneration-entry-records.tar.zst'
decoder = subprocess.Popen(['zstd', '-dc', str(archive)], stdout=subprocess.PIPE)
producer = None
with tarfile.open(fileobj=decoder.stdout, mode='r|') as source:
    for member in source:
        if member.name.endswith('/producer-regeneration-entry-controller.json'):
            producer = json.load(source.extractfile(member))
decoder.stdout.close()
assert decoder.wait() == 0 and producer is not None
inventory = next(x for x in producer['architectures'] if x['arch'] == 'x86')['after_stage']
assert digest(obj) == inventory[str(obj)]['sha256']
layouts = namespace['layouts_from_object'](obj)
controller = json.loads((OUT / (chain + '-controller.json')).read_text())
observer = next(x for x in controller['observers'] if x['app'] == 'otelcol-ebpf-profiler/profiling')
directory = Path(observer['output'])
observed = json.loads((directory / 'observer.json').read_text())
native_log = Path(observer['run']) / 'details/shim-logs/otelcol-ebpf-profiler__profiling.post_rejit.log'
native_ids = {int(x) for x in re.findall(r'native-loader jit-info native fd=\d+ id=(\d+)', native_log.read_text())}
result = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(), image=controller['image'], source_object=dict(path=str(obj), sha256=digest(obj), matches_accepted_producer=True), layout_reader=dict(path=str(reader), sha256=digest(reader)), layouts=layouts, metric_keys=dict(UnwindNativeAttempts=5, UnwindNativeFrames=6), phases={})
result['native_id_source'] = dict(path=str(native_log), sha256=digest(native_log), ids=sorted(native_ids))

def field(data, typ, name, base=0):
    value = layouts[typ]['fields'][name]
    begin = base + value['offset']
    end = begin + value['size']
    assert end <= len(data)
    return int.from_bytes(data[begin:end], 'little', signed=value['signed'])

for phase, state in observed['phases'].items():
    assert state['start_times'] and state['finish_times']
    window = (min(state['start_times']), max(state['finish_times']))
    rows = []
    for capture in state.get('snapshots', []):
        path = directory / capture['path'] / 'unwind-maps/snapshot.json'
        if not path.exists():
            continue
        data = json.loads(path.read_text())
        uptime = float(data['uptime'])
        row = dict(snapshot=str(path), sha256=digest(path), uptime=uptime, inside_window=window[0] <= uptime <= window[1], metrics=[], records=[], program_arrays=[])
        programs = {x['id']: x for x in data['programs']}
        for mapping in data['maps']:
            if mapping['name'] == 'metrics':
                values = {}
                for query in mapping['queries']:
                    if query['returncode'] == 0:
                        raw = bytes.fromhex(query['value'])
                        assert len(raw) % 8 == 0
                        values[query['key']] = sum(int.from_bytes(raw[i:i+8], 'little') for i in range(0, len(raw), 8))
                row['metrics'].append(dict(map_id=mapping['id'], values=values))
            elif mapping['name'] == 'perf_progs':
                targets = []
                for query in mapping['queries']:
                    if query['returncode'] == 0:
                        ident = int.from_bytes(bytes.fromhex(query['value']), 'little')
                        targets.append(dict(slot=query['key'], id=ident, program=programs.get(ident), recorded_native_id=ident in native_ids if phase=='post_rejit' else None))
                row['program_arrays'].append(dict(map_id=mapping['id'], targets=targets))
            elif mapping['name'] == 'per_cpu_records':
                assert mapping['value_size'] == layouts['PerCPURecord']['size']
                stride = (mapping['value_size'] + 7) // 8 * 8
                for query in mapping['queries']:
                    if query['returncode']:
                        continue
                    raw = (path.parent / query['file']).read_bytes()
                    assert len(raw) % stride == 0
                    for cpu, offset in enumerate(range(0, len(raw), stride)):
                        value = raw[offset:offset+stride]
                        trace = layouts['PerCPURecord']['fields']['trace']['offset']
                        unwind = layouts['PerCPURecord']['fields']['state']['offset']
                        row['records'].append(dict(cpu=cpu, map_id=mapping['id'], pid=field(value, 'Trace', 'pid', trace), stack_len=field(value, 'Trace', 'stack_len', trace), unwind_error=field(value, 'UnwindState', 'unwind_error', unwind), tail_calls=field(value, 'PerCPURecord', 'tailCalls')))
        rows.append(row)
    active = sorted((x for x in rows if x['inside_window']), key=lambda x: x['uptime'])
    growth = {}
    for name, key in result['metric_keys'].items():
        groups = collections.defaultdict(list)
        for row in active:
            for metric in row['metrics']:
                groups[metric['map_id']].append(dict(uptime=row['uptime'], value=metric['values'].get(key)))
        growth[name] = [dict(map_id=ident, observations=values, growth=values[-1]['value']-values[0]['value'] if len(values)>1 and all(v['value'] is not None for v in values) else None) for ident, values in groups.items()]
    result['phases'][phase] = dict(window=window, rows=rows, metric_growth=growth, max_stack_len=max((v['stack_len'] for row in active for v in row['records']), default=None), max_tail_calls=max((v['tail_calls'] for row in active for v in row['records']), default=None))
result['scope'] = 'Observed useful unwinding in actual work windows. Excludes outside-window snapshots from growth. C enum keys5/6; sparse non-atomic metrics/records and targets do not establish exact dynamic parity, all interpreter paths, emitted-event delivery or performance.'
destination.write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps({phase: {k:v for k,v in data.items() if k not in ('rows',)} for phase,data in result['phases'].items()}, indent=2))
