from pathlib import Path
import json,os,subprocess,time,urllib.request,traceback
R=Path('/workspaces/kprog-raw/atetframe48')
relay=Path('/workspaces/.agent-state/kprog-lanes/coordinator/spark-relay')
def run(name):
    p=subprocess.run(['python3',str(R/name)],stdin=subprocess.DEVNULL)
    if p.returncode:raise RuntimeError(name+' exit '+str(p.returncode))
def until(path,seconds):
    deadline=time.time()+seconds
    while not path.exists():
        if time.time()>deadline:raise TimeoutError(str(path))
        time.sleep(5)
server=None
try:
    until(R/'candidate.rc',1500)
    assert (R/'candidate.rc').read_text().strip()=='0'
    run('prepare.py')
    if not (R/'load-requests.tsv').read_text().strip():
        (R/'finish-status.json').write_text(json.dumps(dict(status='same-or-retained-or-busy',time=time.time()))+'\n')
    else:
        run('package.py')
        with (R/'server.log').open('ab') as log:
            server=subprocess.Popen(['python3',str(R/'server.py')],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
        (R/'server.pid').write_text(str(server.pid)+'\n')
        for _ in range(20):
            try:
                urllib.request.urlopen('http://127.0.0.1:19448/jobs.json',timeout=2).read();break
            except Exception:time.sleep(1)
        else:raise RuntimeError('HTTP server startup')
        req=relay/'req/atetframe48-1.sh';assert not req.exists() and not (relay/'done/atetframe48-1.sh').exists()
        script='# host: spark1\nset -eu\nD=/home/yunwei37/kprog-verify/atetframe48\nmkdir -p "$D"\ncurl -fsS http://10.42.1.21:19448/load.py -o "$D/worker.py" < /dev/null\nsetsid nohup python3 "$D/worker.py" 1 > "$D/worker.log" 2>&1 < /dev/null &\necho $! > "$D/worker.pid"\ncat "$D/worker.pid"\n'
        temporary=req.with_suffix('.tmp');temporary.write_text(script);temporary.rename(req)
        (R/'relay-submitted.txt').write_text(str(req)+'\n')
        until(R/'atetframe48-001-result.tar.gz',1200)
        run('collect.py')
        (R/'finish-status.json').write_text(json.dumps(dict(status='verdict-indexed',time=time.time()))+'\n')
except Exception as e:
    traceback.print_exc()
    (R/'finish-status.json').write_text(json.dumps(dict(status='incomplete',error=str(e),time=time.time()))+'\n')
finally:
    if server is not None and (R/'atetframe48-001-result.tar.gz').exists():server.terminate()
