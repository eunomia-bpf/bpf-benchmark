from pathlib import Path
import subprocess, time, json, os, sys
R = Path('/workspaces/kprog-raw/atetframe334')
C = Path('/workspaces/.agent-state/kprog-lanes/coordinator')
phase = 'atetframe334-001'

def run(script):
    p = subprocess.run(['python3', str(R / script)], stdin=subprocess.DEVNULL, capture_output=True, text=True)
    (R / (script + '.log')).write_text(p.stdout + p.stderr)
    if p.returncode:
        raise RuntimeError(script + ' exit ' + str(p.returncode))
try:
    deadline = time.time() + 1200
    while not (R / 'generate.rc').exists():
        if time.time() > deadline:
            raise RuntimeError('generation still running; inspect generate.pid')
        time.sleep(5)
    if (R / 'generate.rc').read_text().strip() != '0':
        raise RuntimeError('generation failed; inspect generation logs')
    run('preflight.py')
    if (R / 'finish-status.json').exists():
        sys.exit(0)
    if not (R / 'claim.rc').exists():
        (R / 'finish-status.json').write_text(json.dumps({'status': 'same', 'next': 'retain earlier verdict; save and drop candidate'}) + '\n')
        sys.exit(0)
    claim = int((R / 'claim.rc').read_text())
    if claim in (0, 3):
        (R / 'finish-status.json').write_text(json.dumps({'status': 'retained' if claim == 0 else 'busy', 'claim': claim, 'next': 'read claim.json; no load started'}) + '\n')
        sys.exit(0)
    if claim != 1:
        raise RuntimeError('claim exit ' + str(claim))
    serverlog = (R / 'load-server.log').open('ab')
    server = subprocess.Popen(['python3', str(R / 'load-server.py')], stdin=subprocess.DEVNULL, stdout=serverlog, stderr=subprocess.STDOUT, start_new_session=True)
    (R / 'load-server.pid').write_text(str(server.pid) + '\n')
    ip = subprocess.check_output(['hostname', '-I'], text=True).split()[0]
    request = C / 'spark-relay/req/atetframe334-1.sh'
    script = '# host: spark1\nset -eu\nD=/home/yunwei37/kprog-verify/atetframe334\nmkdir -p "$D"\ncurl -fsS http://' + ip + ':47734/load.py -o "$D/load.py" < /dev/null\nsetsid nohup python3 "$D/load.py" 1 > "$D/worker.log" 2>&1 < /dev/null &\necho worker_pid=$!\n'
    request.write_text(script)
    (R / 'load-submitted.json').write_text(json.dumps({'relay_request': str(request), 'server_pid': server.pid, 'pod_address': ip}) + '\n')
    deadline = time.time() + 900
    while not (R / (phase + '-result.tar.gz')).exists():
        rc = C / 'spark-relay/res/atetframe334-1.rc'
        if rc.exists() and rc.read_text().strip() != '0':
            raise RuntimeError('relay startup failed; inspect relay output')
        if time.time() > deadline:
            raise RuntimeError('load transfer pending; inspect Spark worker and server logs')
        time.sleep(5)
    run('collect.py')
    server.terminate()
    verdict = json.loads((R / 'load-results.json').read_text())[0]['status']
    (R / 'finish-status.json').write_text(json.dumps({'status': verdict, 'next': 'wt.sh land atetframe334' if verdict == 'accepted' else 'record instruction result, wt.sh drop atetframe334, commit receipt'}) + '\n')
except Exception as e:
    (R / 'finish-status.json').write_text(json.dumps({'status': 'error', 'detail': str(e), 'next': 'inspect phase outputs; preserve existing claim and do not repeat a completed load'}) + '\n')
    raise
