from pathlib import Path
import time,tarfile,subprocess,os,signal,traceback,json
R=Path('/workspaces/kprog-raw/atetframe256');D=R/'diagnostic';D.mkdir(exist_ok=True)
deadline=time.time()+1200
try:
    archive=R/'atetframe256-diagnostic-result.tar.gz'
    while not archive.exists():
        if time.time()>deadline:raise TimeoutError('Diagnostic archive not uploaded within 20 minutes; inspect Spark worker.log and recover its existing archive only')
        time.sleep(10)
    with tarfile.open(archive) as t:
        for m in t.getmembers():
            assert m.isfile() and Path(m.name).name==m.name,m.name
            with (D/m.name).open('xb') as f:f.write(t.extractfile(m).read())
    with (R/'analysis.log').open('xb') as f:
        subprocess.run(['python3',str(R/'analyze.py')],stdout=f,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,check=True)
    mode='terminal'
except Exception:
    (R/'collector-error.txt').write_text(traceback.format_exc());mode='pending'
while not (R/'initial-commit.done').exists():
    if time.time()>deadline+60:raise TimeoutError('Initial receipt commit missing')
    time.sleep(2)
subprocess.run(['python3',str(R/'report.py'),mode],check=True,stdin=subprocess.DEVNULL)
message=R/'collection-message.txt';message.write_text('Record post-BZEDvA whole-run diagnostic instruction evidence\n')
with (R/'collection-commit.log').open('xb') as f:
    p=subprocess.run(['/workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh','atetframe256',str(message),*[str(x.relative_to('/workspaces/repository')) for x in sorted(Path('/workspaces/repository/kprog/results/verify-tasks/atetframe256').iterdir()) if x.is_file()]],cwd='/workspaces/repository',stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
(R/'collector.done').write_text(json.dumps({'mode':mode,'commit_exit':p.returncode})+'\n')
if mode=='terminal' and not p.returncode:os.kill(int((R/'server.pid').read_text()),signal.SIGTERM)
