from pathlib import Path
import subprocess,json,hashlib,time,importlib.util,shutil,traceback,os
R=Path('/workspaces/kprog-raw/atetframe95');W=Path('/var/tmp/kprog-worktrees/kprog-atetframe95');T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools');KEY='arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ';B=R/'gen'/KEY/'trusted_arm64.bpf.o';phase='atetframe95-001'
def run(args):return subprocess.run([str(x) for x in args],stdin=subprocess.DEVNULL,capture_output=True,text=True)
def state(s,**kw):R.joinpath('pipeline-state.json').write_text(json.dumps(dict(state=s,**kw),indent=2)+'\n')
def finish(verdict,detail):
    state('complete',verdict=verdict,detail=detail)
    R.joinpath('pipeline.done').write_text(verdict+'\n')
try:
    deadline=time.time()+5400
    state('generation',pid=R.joinpath('generate.pid').read_text().strip())
    while not R.joinpath('generate.rc').exists():
        assert time.time()<deadline,'generation deadline; preserve candidate and logs'
        time.sleep(5)
    assert R.joinpath('generate.rc').read_text().strip()=='0','generation returned an error'
    generated=json.loads((B.parent/'gen.json').read_text());assert generated['status']=='generated'
    commit=run(['git','-C',W,'rev-parse','HEAD']).stdout.strip()
    assert generated['source_commit']==commit and not generated['source_diff']
    old=Path('/workspaces/kprog-raw/atetframe86/recovery88/gen')/KEY/B.name
    comparison=run(['python3',T/'bsame.py',old,B]);assert comparison.returncode in (0,1),comparison.stderr
    R.joinpath('comparison.txt').write_text(comparison.stdout)
    spec=importlib.util.spec_from_file_location('retained_verdict_context',T/'vindex.py');v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
    row=R.joinpath('requests.tsv').read_text().splitlines()[0].split('\t')
    inner=json.loads((Path('/workspaces/kprog-raw/verify-arm64-20261202/inner')/(KEY+'.json')).read_text())
    sha=hashlib.sha256(Path('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b').read_bytes()).hexdigest()
    ctx=v.request_context(row,json.loads((B.parent/'artifacts.json').read_text()),sha,inner)
    assert not any(m['name']=='LINUX_KERNEL_VERSION' for m in ctx['maps'])
    R.joinpath('JJoagQ.context.json').write_text(json.dumps(ctx,indent=2)+'\n')
    if comparison.stdout.startswith('same '):
        lookup=run(['python3',T/'vindex.py','lookup',B,R/'JJoagQ.context.json']);R.joinpath('lookup.json').write_text(lookup.stdout);assert lookup.returncode==0
        finish('retained','same B; zero loads');raise SystemExit(0)
    claim=run(['python3',T/'vindex.py','claim',B,R/'JJoagQ.context.json','atetframe95'])
    R.joinpath('claim.rc').write_text(str(claim.returncode)+'\n');R.joinpath('claim.json').write_text(claim.stdout);R.joinpath('claim.stderr').write_text(claim.stderr)
    if claim.returncode in (0,3):
        finish('retained' if claim.returncode==0 else 'busy','claim skips load');raise SystemExit(0)
    assert claim.returncode==1,claim.stdout+claim.stderr
    prepared=run(['python3',R/'prepare.py']);R.joinpath('prepare.log').write_text(prepared.stdout+prepared.stderr);assert prepared.returncode==0
    dropped=run(['bash','/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh','drop','atetframe95'])
    R.joinpath('worktree-drop.log').write_text(dropped.stdout+dropped.stderr)
    assert dropped.returncode==0,'worktree drop failed'
    serverlog=R.joinpath('server.log').open('ab')
    server=subprocess.Popen(['python3',str(R/'server.py')],stdin=subprocess.DEVNULL,stdout=serverlog,stderr=subprocess.STDOUT,start_new_session=True)
    R.joinpath('server.pid').write_text(str(server.pid)+'\n')
    time.sleep(1);assert server.poll() is None,'transfer server did not start'
    relay=Path('/workspaces/.agent-state/kprog-lanes/coordinator/spark-relay')
    req=relay/'req/atetframe95-1.sh';assert not req.exists() and not (relay/'done'/req.name).exists()
    req.write_text('''# host: spark1
set -eu
D=/home/yunwei37/kprog-verify/atetframe95
mkdir -p "$D"
curl -fsS http://10.42.1.21:19695/load.py -o "$D/load.py"
setsid nohup python3 "$D/load.py" 1 > "$D/worker.log" 2>&1 < /dev/null &
echo $! > "$D/worker.pid"
cat "$D/worker.pid" < /dev/null
''')
    state('load',source_commit=commit,server_pid=server.pid,relay_request=str(req))
    while not R.joinpath(phase+'-result.tar.gz').exists():
        assert time.time()<deadline,'load deadline; preserve reservation and Spark output'
        rc=relay/'res/atetframe95-1.rc'
        assert not rc.exists() or rc.read_text().strip()=='0','relay launch returned an error'
        time.sleep(5)
    collected=run(['python3',R/'collect.py']);R.joinpath('collect.log').write_text(collected.stdout+collected.stderr);assert collected.returncode==0,collected.stderr[-1200:]
    records=json.loads(R.joinpath('load-results.json').read_text());verdict=records[0]['status']
    server.terminate();server.wait(timeout=10);R.joinpath('server.stopped').write_text('complete\n')
    # Leave source landing/drop and the receipt update for the coordinator's
    # next bounded turn, with the completed indexed verdict already durable.
    finish(verdict,'one changed B loaded once and durably indexed; review result, then land on gain or save/drop')
except Exception:
    R.joinpath('pipeline-error.txt').write_text(traceback.format_exc());state('error',detail=traceback.format_exc().splitlines()[-1]);raise
finally:
    if W.exists():
        dropped=run(['bash','/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh','drop','atetframe95'])
        R.joinpath('worktree-drop.log').write_text(dropped.stdout+dropped.stderr)
