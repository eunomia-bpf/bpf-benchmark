from pathlib import Path
import datetime,json,subprocess,time,traceback,shutil
R=Path('/workspaces/kprog-raw/atetframe318')
C=Path('/workspaces/.agent-state/kprog-lanes/coordinator')
W=Path('/var/tmp/kprog-worktrees/kprog-atetframe318')
D=Path('/workspaces/repository/kprog/results/verify-tasks/atetframe318')
DEADLINE=time.time()+1500
STATE={'state':'generation running','tetragon':'0/1','next':'Read generate.rc, measure frame, compare with retained B, claim and load only changed B once.'}
def run(args,name):
    with (R/name).open('w') as f:
        p=subprocess.run(args,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
    if p.returncode:raise RuntimeError(name+' exit '+str(p.returncode))
def ready(p):
    while not p.exists():
        if time.time()>DEADLINE:raise TimeoutError('Pipeline deadline; resume only the missing step')
        time.sleep(3)
def save():
    D.mkdir(parents=True,exist_ok=True)
    (R/'completion-state.json').write_text(json.dumps(STATE,indent=2)+'\n')
    source=(R/'source-commit.txt').read_text().strip()
    details=STATE.get('details','')
    jobs=[]
    for name in ('generate','completion','load-server'):
        p=R/(name+'.pid')
        if p.exists():jobs.append(name+' PID '+p.read_text().strip())
    text=f'''atetframe318: equivalent arithmetic for native byte case selection.

Candidate commits:
Restored 07ea518fc0 as {(R/'restored-base.txt').read_text().strip()}.
Restored 853c26a543 as acc7504897.
{source}: Express native byte case selection with equivalent arithmetic.
Design: a once-verified, faithful ISA interpreter specialized to the target program.

Retained B at 6391bd5e8d: refused at B222136 / P0x1d48 after 2,797,109 processed; frame 472 B, rounded chain 480 B.
Retained B at 853c26a543: refused at B94682 / P0x1bb8 after 4,405,273 processed; frame 464 B, rounded chain 480 B. The jump-complexity diagnostic is attached to the native equality backedge (comparison P0x1bb4). Native proof mapping is in proof-loop-mapping.json.
The recognized loop's two byte conditional selections are represented by unsigned arithmetic. Values, flags, read order and exits are preserved. Four focused tests pass, including all 256 byte values and 103,424 ordered native comparison cases for both preprocessing paths.

State: {STATE['state']}
{details}
Named counts (accepted/total): BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> {STATE['tetragon']}; Tracee 0/0 -> 0/0. Application-wide counts come from the coordinator census.
Source and verification-tool commit: {source}
Exact next step: {STATE['next']}
Jobs: {'; '.join(jobs)}. Generation expected near 2026-12-07T12:12Z, completion deadline near 2026-12-07T12:30Z.
Raw output: {R}/.
'''
    for p in (D/'README.md',D/'result.md',C/'cx/atetframe318/result.md',C/'cxc/atetframe318/result.md'):
        p.write_text(text)
    names=['completion-state.json','source-commit.txt','focused-tests.log','candidate-commit.log','previous-instruction-evidence.json','previous-loop-evidence.json','native-loop-mapping.json','proof-loop-mapping.json','candidate-comparisons.json','candidate-frame-chain.json','candidate-frame-measurements.json','frame-evidence.json','candidate-instruction-evidence.json','candidate-loop-evidence.json','load-results.json','post-BZEDvA.context.vlog.txt','source-pc-map.json','copy-lowering-evidence.json','completion-error.txt','finish.py']
    for name in names:
        if (R/name).exists():shutil.copyfile(R/name,D/name)
    (R/'receipt-message.txt').write_text('Record native byte selection lowering and per-program verification progress\n')
    paths=[str(p.relative_to('/workspaces/repository')) for p in sorted(D.iterdir()) if p.is_file()]
    with (R/'receipt-commit.log').open('w') as log:
        p=subprocess.run(['bash',str(C/'csub/commit.sh'),'atetframe318',str(R/'receipt-message.txt'),*paths],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
    if p.returncode not in (0,3):raise RuntimeError('Receipt commit exit '+str(p.returncode))
    # Exit 3 means the receipt was committed; preserve that result and push log.
    if p.returncode==3:(R/'receipt-push-pending.txt').write_text('Receipt committed; push failed. Read receipt-commit.log.\n')
def finish():
    ready(R/'receipt.ready')
    ready(R/'generate.rc')
    if (R/'generate.rc').read_text().strip()!='0':raise RuntimeError('generation failed; read generate.log')
    for name in ('frame.py','check-frame-chain.py'):
        try:run(['python3',str(R/name)],name+'.log')
        except RuntimeError:
            if (R/'frame-unloaded.json').exists():
                STATE.update(state='frame recorded; unloaded',details=(R/'frame-unloaded.json').read_text(),next='Reduce the measured rounded call chain below 513 B without changing native semantics.');return
            raise
    run(['python3',str(R/'prepare-candidate.py')],'prepare.log')
    record=json.loads((R/'candidate-comparisons.json').read_text())[0]
    if record['claim_exit']==1:
        ready(R/'atetframe318-001-result.tar.gz')
        for name in ('collect.py','map-verdict.py','loop-evidence.py'):run(['python3',str(R/name)],name+'.log')
        verdict=json.loads((R/'load-results.json').read_text())[0]['status']
        STATE.update(state='changed B first verdict recorded',details=(R/'post-BZEDvA.context.vlog.txt').read_text().strip())
    elif record['claim_exit']==0:
        verdict=record['retained']['verdict']
        STATE.update(state='retained verdict reused; zero loads',details=json.dumps(record))
    else:
        verdict='busy';STATE.update(state='busy reservation; zero loads',details=json.dumps(record))
    if verdict=='accepted':
        run(['bash',str(C/'wt.sh'),'land','atetframe318'],'land.log')
        STATE.update(state='accepted and landed',tetragon='1/1',next='Named request accepted; coordinator census records application-wide counts at landed source.')
        STATE['details']+='; '+(R/'land.log').read_text()[-400:]
    else:
        STATE['next']='Read candidate-instruction-evidence.json and candidate-loop-evidence.json. Compare with B94682 / P0x1bb8 / 4405273 and B222136 / P0x1d48 / 2797109; restore the saved candidate chain and change the next measured native value. A busy claim requires the owner verdict before any load.'
        run(['bash',str(C/'wt.sh'),'drop','atetframe318'],'drop.log')
        STATE['state']+='; committed candidate saved and worktree removed'
if __name__ == '__main__':
    try:
        finish()
    except Exception:
        err=traceback.format_exc();(R/'completion-error.txt').write_text(err)
        STATE.update(state='continuation required',details=err[-1200:],next='Read completion-error.txt and the preserved outputs. Resume only the first incomplete step; never repeat a claim or load. Candidate 8d55453bb0 and its restored parents remain in the object store.')
        if W.exists() and (R/'generate.rc').exists():
            try:run(['bash',str(C/'wt.sh'),'drop','atetframe318'],'drop-after-error.log')
            except Exception:STATE['details']+='; inspect drop-after-error.log'
    save()
    (R/'completion.done').write_text(datetime.datetime.now(datetime.timezone.utc).isoformat()+'\n')
