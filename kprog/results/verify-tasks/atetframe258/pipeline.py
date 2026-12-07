from pathlib import Path
import json, subprocess, time, shutil, traceback, os, signal, sys
R=Path('/workspaces/kprog-raw/atetframe258')
C=Path('/workspaces/.agent-state/kprog-lanes/coordinator')
W=Path('/var/tmp/kprog-worktrees/kprog-atetframe258')
M=Path('/workspaces/repository')

def run(name,args):
    with (R/name).open('w') as out:
        p=subprocess.run(args,stdin=subprocess.DEVNULL,stdout=out,stderr=subprocess.STDOUT)
    (R/(name+'.rc')).write_text(str(p.returncode)+'\n')
    if p.returncode: raise RuntimeError(name+' exit '+str(p.returncode))

def loadjson(name,default):
    p=R/name
    return json.loads(p.read_text()) if p.exists() else default

def receipt(state,error=None):
    source=(R/'source-commit.txt').read_text().strip()
    frame=loadjson('frame-evidence.json',{})
    loads=loadjson('load-results.json',[])
    comparisons=loadjson('candidate-comparisons.json',[])
    running=state=='generation-running'
    accepted=state=='landed'
    nextstep=('Read complete.json after the pipeline exits; it compares the generated B with the retained atetframe254 B, claims a changed B, loads a reserved B once on Spark in a 16 GiB guest, indexes its verdict, and lands a named gain or saves and drops the candidate.' if running else
        'The named request is accepted on landed source; the coordinator census may count it.' if accepted else
        'Read the candidate comparison, frame evidence and indexed load result together. If refused at the processing limit, map the first refusal to this candidate source and select the next differing live value. Do not repeat the ordinary load or the predecessor diagnostic. Restore candidate '+source+' dependencies in a fresh task worktree for the next source change.')
    text=f'''atetframe258: one cursor for fixed native stack release.

Candidate {source}: restore the retained 4778e5856e frame-root dependencies and lower a fixed positive SP release with one clipped byte cursor. Design basis: kprog/docs/design.md, a once-verified faithful ISA interpreter specialized to the target native code. All 28 focused tests pass; the executable release comparison covers 27,204 cases, including partial intersections, empty intersections and signed wrap, preserving byte values, ordered independent reads and tags.

The collector.done and instruction-evidence.json were read once. The captured B at 4778e5856e remains refused at the processing limit after 16,777,217 visits, frame 472 B. The three largest native regions are P0x1978 (add sp, sp, #0x50), 3,157,672 visits; P0x1968 (ldp x20, x19, [sp, #64]), 2,206,545 visits; P0x196c (ldp x22, x21, [sp, #48]), 1,864,560 visits. At the leading release loop B102539 R5 has 10 forms (group count), and B102540 R0 has 10 forms (byte cursor). They represent related induction progress, rather than ten equal native values. The cursor change removes the redundant group representation. In the paired restore region, fp-176 has 14 forms, including scalar and map-value intervals; those forms retain their measured distinctions.

Correctness argument: when signed new SP is greater than old SP, monotone clipping gives first <= end and end-first <= COUNT. Eight-byte groups followed by the short tail enumerate exactly first..end-1 once, in ascending order. Both versions read a fresh environment byte for each position and clear exactly the tags of intersecting eight-byte words. Signed wrap keeps the original no-release path. No native memory access or result is removed.

State: {state}. Error: {error or 'none'}. Candidate frame: {abs(frame['deepest_direct_access']) if frame else 'pending'} B; instruction slots: {frame.get('instructions','pending')}; actual new verdicts: {[x.get('status') for x in loads]}. Verification source is recorded in candidate-comparisons.json. Same, retained and busy comparisons end before a load. The old transfer service PID 1037340 had already exited at collection; new service ends after load collection.

Named application counts before -> after: Tetragon 0/1 -> {int(accepted)}/1; BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tracee 0/0 -> 0/0. Full application totals belong to the coordinator census.

Exact next step: {nextstep}
Blocker: {error or ('first changed-B verdict pending' if running else 'none' if accepted else 'named request has no landed acceptance')}.
Generation PID {(R/'generation.pid').read_text().strip()}; pipeline PID {(R/'pipeline.pid').read_text().strip() if (R/'pipeline.pid').exists() else 'not started'}. Generation expected 2-10 minutes; a reserved first load expected 5-15 minutes after transfer. Outputs: {R}/generate.rc, frame-evidence.json, candidate-comparisons.json, load-results.json, complete.json. Generation alone has a 6 GiB limit; guest loads use 16 GiB outside that limit.
'''
    dest=M/'kprog/results/verify-tasks/atetframe258';dest.mkdir(parents=True,exist_ok=True)
    for p in [dest/'README.md',dest/'result.md',C/'cx/atetframe258/result.md',R/'result.md']:p.write_text(text)
    for n in ['instruction-evidence.json','source-commit.txt','focused-tests.log','release-tests.log','full-focused-tests.log','frame-evidence.json','candidate-frame-measurements.json','candidate-comparisons.json','load-results.json','complete.json','transfer.json','pipeline.py']:
        if (R/n).exists():shutil.copyfile(R/n,dest/n)
    for p in R.glob('*.vlog.txt'):shutil.copyfile(p,dest/p.name)
    if (R/'results').exists():
        for p in (R/'results').glob('*/*'):
            if p.name.endswith(('.json','.log.gz')):shutil.copyfile(p,dest/p.name)
    message=R/'receipt-message.txt';message.write_text('Record fixed stack-release cursor evidence and named verification state\n')
    run('receipt-commit.log',[str(C/'csub/commit.sh'),'atetframe258',str(message),*[str(p.relative_to(M)) for p in sorted(dest.iterdir()) if p.is_file()]])

def await_path(path,timeout):
    deadline=time.monotonic()+timeout
    while not path.exists():
        if time.monotonic()>deadline:raise TimeoutError(str(path))
        time.sleep(3)

def stop_service():
    p=R/'server.pid'
    if p.exists():
        pid=int(p.read_text())
        try:
            cmd=Path('/proc')/str(pid)/'cmdline'
            if cmd.exists() and str(R/'server.py').encode() in cmd.read_bytes():os.kill(pid,signal.SIGTERM)
        except ProcessLookupError:pass

if len(sys.argv)>1 and sys.argv[1]=='initial':
    receipt('generation-running');raise SystemExit(0)
try:
    await_path(R/'generate.rc',1200)
    if (R/'generate.rc').read_text().strip()!='0':raise RuntimeError('generation exit '+(R/'generate.rc').read_text().strip())
    run('frame.log',['python3',str(R/'frame.py')])
    run('prepare.log',['python3',str(R/'prepare-candidate.py')])
    if (R/'jobs.json').exists():
        await_path(R/'atetframe258-001-result.tar.gz',1800)
        run('collect.log',['python3',str(R/'collect.py')])
    loads=loadjson('load-results.json',[])
    comparisons=loadjson('candidate-comparisons.json',[])
    accepted=any(x['status']=='accepted' for x in loads) or any(x.get('retained',{}).get('verdict')=='accepted' for x in comparisons)
    if accepted:
        run('land.log',['bash',str(C/'wt.sh'),'land','atetframe258']);state='landed'
    else:
        run('drop.log',['bash',str(C/'wt.sh'),'drop','atetframe258']);state='saved-and-dropped'
    stop_service()
    (R/'complete.json').write_text(json.dumps(dict(state=state,accepted=accepted,error=None,source_commit=(R/'source-commit.txt').read_text().strip()),indent=2)+'\n')
    receipt(state)
except Exception as exc:
    (R/'pipeline-error.txt').write_text(traceback.format_exc())
    (R/'complete.json').write_text(json.dumps(dict(state='blocked',accepted=False,error=str(exc)),indent=2)+'\n')
    receipt('blocked',str(exc))
