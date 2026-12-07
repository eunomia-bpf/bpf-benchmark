from pathlib import Path
import datetime,json,subprocess,time,traceback,shutil
R=Path('/workspaces/kprog-raw/atetframe320')
C=Path('/workspaces/.agent-state/kprog-lanes/coordinator')
W=Path('/var/tmp/kprog-worktrees/kprog-atetframe320')
D=Path('/workspaces/repository/kprog/results/verify-tasks/atetframe320')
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
    text=f'''atetframe320: hoist the invariant native byte comparison equality bound.

Candidate commits (production and focused tests):
80643312ea: Carry native byte-comparison lowering into the next return-tag step (restored ac4acf598b).
bb4ea008e3: Keep the saved link-register tag independent of sibling frame tags (restored acc7504897).
72b9052bbe: Express native byte case selection with equivalent arithmetic (restored 8d55453bb0).
{source}: Hoist the invariant native byte comparison equality bound.
Design: a once-verified, faithful ISA interpreter specialized to the target program.

Retained B at 6391bd5e8d: refused at B222136 / P0x1d48 after 2,797,109 processed; frame 472 B.
Retained B at 853c26a543: refused at B94682 / P0x1bb8 after 4,405,273 processed; frame 464 B; 65,537 jumps.
Retained B at 8d55453bb0: refused at B94639 / P0x1b70 after 4,626,261 processed; frame 464 B, rounded chain 480 B; 65,537 jumps.
The measured loop has invariant X10. The candidate uses min(X10,100) as its iterator endpoint. It preserves each native head comparison for NZCV on zero-byte exits and restores the equality head register and flags on exhaustion. Values, read order and exits are preserved. Four focused tests pass, including 180,992 ordered comparison cases on both preprocessing paths and all 256 byte case selections.

State: {STATE['state']}
{details}
Named counts (accepted/total): BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> {STATE['tetragon']}; Tracee 0/0 -> 0/0. Application counts come from the coordinator census.
Source and verification-tool commit: {source}
Exact next step: {STATE['next']}
Jobs: {'; '.join(jobs)}. Generation expected near 2026-12-07T12:35Z; completion deadline near 2026-12-07T12:50Z. Check completion.done before resuming any missing step. Detached jobs use the first free result path and never repeat a claim or completed load.
Raw output: {R}/.
'''
    for p in (D/'README.md',D/'result.md',C/'cx/atetframe320/result.md',C/'cxc/atetframe320/result.md'):
        p.write_text(text)
    names=['completion-state.json','source-commit.txt','focused-tests.log','candidate-commit.log','previous-instruction-evidence.json','previous-loop-evidence.json','native-loop-mapping.json','proof-loop-mapping.json','candidate-comparisons.json','candidate-frame-chain.json','candidate-frame-measurements.json','frame-evidence.json','candidate-instruction-evidence.json','candidate-loop-evidence.json','load-results.json','post-BZEDvA.context.vlog.txt','source-pc-map.json','previous-vlog.txt','completion-error.txt','finish.py']
    for name in names:
        if (R/name).exists():shutil.copyfile(R/name,D/name)
    (R/'receipt-message.txt').write_text('Record invariant comparison bound lowering and per-program verification progress\n')
    paths=[str(p.relative_to('/workspaces/repository')) for p in sorted(D.iterdir()) if p.is_file()]
    with (R/'receipt-commit.log').open('w') as log:
        p=subprocess.run(['bash',str(C/'csub/commit.sh'),'atetframe320',str(R/'receipt-message.txt'),*paths],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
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
        ready(R/'atetframe320-001-result.tar.gz')
        for name in ('collect.py','map-verdict.py','loop-evidence.py'):run(['python3',str(R/name)],name+'.log')
        verdict=json.loads((R/'load-results.json').read_text())[0]['status']
        STATE.update(state='changed B first verdict recorded',details=(R/'post-BZEDvA.context.vlog.txt').read_text().strip())
    elif record['claim_exit']==0:
        verdict=record['retained']['verdict']
        STATE.update(state='retained verdict reused; zero loads',details=json.dumps(record))
    else:
        verdict='busy';STATE.update(state='busy reservation; zero loads',details=json.dumps(record))
    if verdict=='accepted':
        run(['bash',str(C/'wt.sh'),'land','atetframe320'],'land.log')
        STATE.update(state='accepted and landed',tetragon='1/1',next='Named request accepted; coordinator census records application-wide counts at landed source.')
        STATE['details']+='; '+(R/'land.log').read_text()[-400:]
    else:
        STATE['next']='Read candidate-instruction-evidence.json and candidate-loop-evidence.json. Compare with B94639 / P0x1b70 / 4626261 and B94682 / P0x1bb8 / 4405273, each at 65537 jumps. Continue from the new first refusal while preserving native flags, memory order and exits. A busy reservation requires the owner verdict before any load.'
        run(['bash',str(C/'wt.sh'),'drop','atetframe320'],'drop.log')
        STATE['state']+='; committed candidate saved and worktree removed'
if __name__ == '__main__':
    try:
        finish()
    except Exception:
        err=traceback.format_exc();(R/'completion-error.txt').write_text(err)
        STATE.update(state='continuation required',details=err[-1200:],next='Read completion-error.txt and the preserved outputs. Resume only the first incomplete step; never repeat a claim or load. Candidate b3dc2b98df and its restored parents remain in the object store.')
        if W.exists() and (R/'generate.rc').exists():
            try:run(['bash',str(C/'wt.sh'),'drop','atetframe320'],'drop-after-error.log')
            except Exception:STATE['details']+='; inspect drop-after-error.log'
    save()
    (R/'completion.done').write_text(datetime.datetime.now(datetime.timezone.utc).isoformat()+'\n')
