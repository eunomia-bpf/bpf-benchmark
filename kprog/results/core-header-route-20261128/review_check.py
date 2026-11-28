"""Read completed and in-flight frozen checks without changing a guest or result."""
from pathlib import Path
import ast, datetime, hashlib, json, re, sys

ROOT = Path('/workspaces/repository')
OUT = Path(__file__).resolve().parent
label = sys.argv[1]
destination = OUT / (label + '.json')
assert not destination.exists(), destination
source = ast.parse((OUT / 'check_x86.py').read_text())
function = next(n for n in source.body if isinstance(n, ast.FunctionDef) and n.name == 'native_events')
namespace = {'re': re}
exec(compile(ast.Module(body=[function], type_ignores=[]), 'check_x86.py:native_events', 'exec'), namespace)
controller = json.loads((OUT / 'x86-check-controller.json').read_text())
finished = {}
case_log = OUT / 'x86-check/logs/check.log'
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
report['completed_apps'] = len(finished)
destination.write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(dict(path=str(destination), completed_apps=len(finished), apps=[dict(app=x['app'], status=x['status'], installs=x.get('native', {}).get('installed_count'), native_failures=x.get('native', {}).get('failed_count'), poison_failures=x.get('native', {}).get('poison_failure_count'), marker_mentions=x.get('native', {}).get('marker_mentions')) for x in report['apps']]), indent=2))
