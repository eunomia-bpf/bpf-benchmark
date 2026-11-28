"""Read completed and in-flight frozen checks without changing a guest or result."""
from pathlib import Path
import ast, datetime, hashlib, json, re, sys

ROOT = Path('/workspaces/repository')
OUT = Path(__file__).resolve().parent
label = sys.argv[1]
chain = sys.argv[2] if len(sys.argv)>2 else 'x86-check'
destination = OUT / (label + '.json')
assert not destination.exists(), destination
source = ast.parse((OUT / 'check_x86.py').read_text())
function = next(n for n in source.body if isinstance(n, ast.FunctionDef) and n.name == 'native_events')
namespace = {'re': re}
exec(compile(ast.Module(body=[function], type_ignores=[]), 'check_x86.py:native_events', 'exec'), namespace)
controller = json.loads((OUT / (chain+'-controller.json')).read_text())
finished = {}
case_log = OUT / chain / 'logs/check.log'
if case_log.exists():
    for line in case_log.read_text().splitlines():
        match = re.fullmatch(r'(\S+) check (\S+) rc=(-?\d+) run=(.*)', line)
        assert match, line
        finished[match[2]] = dict(ended_utc=match[1], returncode=int(match[3]), run=match[4])
report = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
              controller_status=controller['status'], image=controller['image'], apps=[],
              scope='Partial actual native-install ledger. Pending apps are unknown; zero failures is not equal-work or full native-coverage acceptance.')
for app in controller['apps']:
    observer = next((x for x in controller['observers'] if x['app'] == app), None)
    done = finished.get(app)
    row = dict(app=app, case=done, observer=observer)
    report['apps'].append(row)
    run = Path(done['run']) if done and done['run'] else Path(observer['run']) if observer else None
    if run is None:
        row['status'] = 'not_started'
        continue
    row['status'] = 'completed' if done else 'in_flight'
    key = app.replace('/', '__')
    log = run / 'details/shim-logs' / (key + '.post_rejit.log')
    if log.exists():
        row['native'] = namespace['native_events'](log)
        text = log.read_text()
        row['native']['sha256'] = hashlib.sha256(log.read_bytes()).hexdigest()
        row['native']['marker_mentions'] = text.count('__kprog_core_poisoned')
        row['native']['skipped_feature_probes'] = [line for line in text.splitlines() if 'native-loader skipped feature probe' in line]
        row['native']['program_ids'] = [dict(role=m[1], fd=int(m[2]), id=int(m[3]), name=m[4]) for m in re.finditer(r'native-loader jit-info (original|native) fd=(\d+) id=(\d+) type=\d+ name=(\S+)', text)]
    app_file = run / 'details/apps' / (key + '.json')
    if app_file.exists():
        data = json.loads(app_file.read_text())
        row['app_result'] = dict(path=str(app_file), sha256=hashlib.sha256(app_file.read_bytes()).hexdigest(), status=data['status'], error=data['error'])
        row['phases'] = {}
        for phase in ('baseline', 'post_rejit'):
            value = data.get(phase)
            if not value:
                continue
            row['phases'][phase] = dict(programs=list(value.get('bpf', {}).values()), workloads=[])
            for workload in value.get('workloads', []):
                components = workload.get('components', [workload])
                row['phases'][phase]['workloads'].append(dict(name=workload.get('workload_name'), components=[{k: c[k] for k in ('workload_name', 'config', 'returncode', 'duration_s', 'stdout', 'stderr') if k in c} for c in components]))
        if len(row['phases']) == 2:
            shape = lambda phase: [(w['name'], [(c.get('workload_name'), c.get('config')) for c in w['components']]) for w in row['phases'][phase]['workloads']]
            row['same_workload_config'] = shape('baseline') == shape('post_rejit')
            row['same_workload_config_scope'] = 'Same launch configuration only; actual BPF/native work still requires program/map/work evidence.'
        if 'native' in row and 'post_rejit' in row['phases']:
            native_ids = {x['id'] for x in row['native']['program_ids'] if x['role'] == 'native'}
            programs = row['phases']['post_rejit']['programs']
            active = [x for x in programs if x['run_cnt_delta'] > 0]
            row['measured_native_coverage'] = dict(active_programs=len(active), active_native_programs=sum(x['id'] in native_ids for x in active), active_without_native_id=[x for x in active if x['id'] not in native_ids], scope='Recorded app post-phase counters only. Does not cover zero-count programs, feature probes or internal programs omitted from app counters.')
    if observer:
        evidence = Path(observer['output']) / 'observer.json'
        if evidence.exists():
            observed = json.loads(evidence.read_text())
            row['snapshots'] = dict(path=str(evidence), sha256=hashlib.sha256(evidence.read_bytes()).hexdigest(), observer_exception=observed.get('exception'), phases={})
            for phase, value in observed['phases'].items():
                starts, ends = value.get('start_times', []), value.get('finish_times', [])
                window = (min(starts), max(ends)) if starts and ends else None
                snapshots = []
                for capture in value.get('snapshots', []):
                    folder = Path(observer['output']) / capture['path']
                    maps = folder / 'maps/snapshot.json'
                    record = dict(path=str(folder), started=capture['started_monotonic'], ended=capture.get('ended_monotonic'), exception=capture.get('exception'), command_returncodes=[x['returncode'] for x in capture.get('commands', [])])
                    if maps.exists():
                        values = json.loads(maps.read_text())
                        uptime = float(values['uptime'])
                        record.update(map_snapshot_sha256=hashlib.sha256(maps.read_bytes()).hexdigest(), map_uptime=uptime, map_inside_phase=window[0] <= uptime <= window[1] if window else None, map_count=len(values['maps']), program_count=len(values['programs']))
                    snapshots.append(record)
                row['snapshots']['phases'][phase] = dict(window=window, observations=snapshots)
    for phase, values in row.get('phases', {}).items():
        packets = []
        for workload in values['workloads']:
            for component in workload['components']:
                found = re.findall(r'pkts-sofar:\s*(\d+)\s+errors:\s*(\d+)', component.get('stdout', ''))
                if found:
                    packets.append(dict(worker=component.get('workload_name'), sent=int(found[-1][0]), errors=int(found[-1][1]), returncode=component.get('returncode')))
        if packets:
            values['packet_workers'] = packets
            names = {'cilium/agent': 'cil_from_contai', 'katran': 'balancer_ingres'}
            if app in names:
                values['packet_entry_programs'] = [p for p in values['programs'] if p['name'] == names[app] and p['run_cnt_delta'] > 0]
report['completed_apps'] = len(finished)
destination.write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(dict(path=str(destination), completed_apps=len(finished), apps=[dict(app=x['app'], status=x['status'], installs=x.get('native', {}).get('installed_count'), native_failures=x.get('native', {}).get('failed_count'), poison_failures=x.get('native', {}).get('poison_failure_count'), marker_mentions=x.get('native', {}).get('marker_mentions')) for x in report['apps']]), indent=2))
