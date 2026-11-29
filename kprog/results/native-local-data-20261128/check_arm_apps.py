"""Run the frozen ARM six-app functional check and retain each case outcome."""
from pathlib import Path
import datetime, fcntl, json, os, re, subprocess, sys, time, traceback

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
if len(sys.argv) != 3:
    raise SystemExit('usage: check_arm_apps.py OUTPUT ROOT_CONTROLLER')
OUT = HERE / sys.argv[1]
ROOT_CONTROLLER = ROOT / sys.argv[2]
OUT.mkdir(exist_ok=False)
ENTRY = ROOT / 'kprog/perf/one-image-arm64/Makefile'
os.sched_setaffinity(0, {16, 17, 18, 19})
state = dict(pid=os.getpid(), started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
             status='running', checks=[], scope='Frozen default ARM six-app check,4vCPU/8G/Cortex-A57 TCG/1x10s/stats-on; host16-19,imageSH,no timing lock or guest wiring changes. Functional diagnostics only.')

def save():
    (OUT / 'controller.json').write_text(json.dumps(state, indent=2) + '\n')

def image():
    return subprocess.check_output(['docker', 'image', 'inspect', '--format', '{{.Id}}',
                                    'bpf-benchmark/runner-runtime:arm64'], text=True).strip()

def collect():
    path = OUT / 'logs/check.log'
    if not path.exists():
        return
    rows = []
    for line in path.read_text().splitlines(keepends=True):
        if not line.endswith('\n'):
            break
        line = line.rstrip('\n')
        match = re.fullmatch(r'(\S+) check (\S+) rc=(-?\d+) run=(.*)', line)
        if not match:
            raise RuntimeError(('unparsed case result', line))
        row = dict(ended_utc=match[1], app=match[2], returncode=int(match[3]), run=match[4])
        if row['run']:
            run = Path(row['run'])
            key = row['app'].replace('/', '__')
            app = run / 'details/apps' / (key + '.json')
            if app.exists():
                data = json.loads(app.read_text())
                row.update(app_status=data['status'], app_error=data['error'], app_json=str(app))
            log = run / 'details/shim-logs' / (key + '.post_rejit.log')
            if log.exists():
                text = log.read_text()
                row['native'] = dict(log=str(log), installed=text.count('native-loader replaced prog='),
                                     failed=text.count('native-loader failed prog='))
        rows.append(row)
    state['checks'] = rows

try:
    save()
    with open('/workspaces/.agent-state/kprog-lanes/locks/image', 'a') as lock:
        fcntl.flock(lock, fcntl.LOCK_SH)
        root = json.loads(ROOT_CONTROLLER.read_text())
        state['root_controller'] = str(ROOT_CONTROLLER)
        assert root['status'] == 'complete'
        state.update(image=image(), source_revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip())
        command = ['make', '-f', str(ENTRY), 'check', 'LOGS=' + str(OUT / 'logs')]
        state['command'] = command
        save()
        with (OUT / 'check.log').open('wb') as stream:
            process = subprocess.Popen(command, cwd=ROOT, stdin=subprocess.DEVNULL, stdout=stream, stderr=subprocess.STDOUT)
            try:
                while process.poll() is None:
                    collect()
                    state['heartbeat_utc'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
                    save()
                    time.sleep(15)
            finally:
                state['make_returncode'] = process.wait()
        collect()
        state['functional_pass'] = len(state['checks']) == 6 and all(
            row['returncode'] == 0 and row.get('app_status') == 'ok' and row.get('native', {}).get('failed') == 0
            for row in state['checks'])
        state.update(image_after=image(), status='complete')
except Exception:
    state.update(status='failed', exception=traceback.format_exc())
finally:
    state['ended_utc'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    save()
raise SystemExit(0 if state.get('functional_pass') else 1)
