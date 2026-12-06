from pathlib import Path
import json, os, signal, subprocess, time, traceback
R = Path('/workspaces/kprog-raw/atetframe223')
PREV = Path('/workspaces/kprog-raw/atetframe222')
RES = Path('/workspaces/.agent-state/kprog-lanes/coordinator/spark-relay/res')
start = time.time()
def state(**kw):
    (R / 'collector-state.json').write_text(json.dumps(dict(pid=os.getpid(), **kw), indent=2) + '\n')
try:
    state(state='recovery-dispatched')
    while not (PREV / 'atetframe222-001-result.tar.gz').exists():
        rc = RES / 'atetframe223-1.rc'
        if rc.exists() and int(rc.read_text()) != 0:
            raise RuntimeError('Recovery relay exit ' + rc.read_text().strip() + '; inspect response; no additional load started by collector')
        if time.time() - start > 1800:
            raise RuntimeError('Collection pending at 30-minute deadline; inspect worker before any continuation')
        time.sleep(5)
    assert not (PREV / 'analysis.done').exists(), 'Analysis already completed; read existing results'
    with (R / 'analysis.log').open('xb') as f:
        p = subprocess.run(['python3', str(PREV / 'analyze.py')], stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT)
    (R / 'analysis.rc').write_text(str(p.returncode) + '\n')
    if p.returncode:
        raise RuntimeError('Collection received; analysis exit ' + str(p.returncode) + '; inspect analysis.log')
    for n in ['diagnostic-summary.json', 'instruction-counts.json', 'vlog.txt']:
        (R / n).write_bytes((PREV / n).read_bytes())
    pid = 420263
    cmd = Path('/proc') / str(pid) / 'cmdline'
    if cmd.exists():
        expected = b'python3\0/workspaces/kprog-raw/atetframe222/server.py\0'
        assert cmd.read_bytes() == expected, 'Transfer server PID changed; leave current process alone'
        os.kill(pid, signal.SIGTERM)
        (R / 'server-stopped.json').write_text(json.dumps(dict(pid=pid, after='collection and analysis')) + '\n')
    state(state='diagnostic-analyzed', summary=str(R / 'diagnostic-summary.json'))
except Exception:
    (R / 'collector.error').write_text(traceback.format_exc())
    state(state='needs-continuation')
