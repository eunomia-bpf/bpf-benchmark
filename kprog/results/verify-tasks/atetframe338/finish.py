from pathlib import Path
import time,json,subprocess,traceback,runpy,datetime,shutil
R=Path('/workspaces/kprog-raw/atetframe338')
C=Path('/workspaces/.agent-state/kprog-lanes/coordinator')
W=Path('/var/tmp/kprog-worktrees/kprog-atetframe338')
DEADLINE=time.time()+1800
STATE=dict(state='generation running; comparison and first-load pipeline active',tetragon='0/1',next='Read completion.done and completion-state.json; if incomplete, read generate.rc and completion.log and resume only the first incomplete stage. Do not repeat a claim or load.')

def run(args,name):
    with (R/name).open('w') as f:
        p=subprocess.run(args,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
    if p.returncode:raise RuntimeError(name+' exit '+str(p.returncode))

def ready(path):
    while not path.exists():
        if time.time()>DEADLINE:raise TimeoutError('Completion deadline; resume first missing stage only')
        time.sleep(3)

def finish():
    ready(R/'receipt.ready');ready(R/'generate.rc')
    if (R/'generate.rc').read_text().strip()!='0':raise RuntimeError('Generation failed; read generate.log')
    run(['python3',str(R/'frame.py')],'frame.py.log')
    try:run(['python3',str(R/'check-frame-chain.py')],'check-frame-chain.py.log')
    except RuntimeError:
        if not (R/'frame-unloaded.json').exists():raise
        STATE.update(state='frame recorded; unloaded',details=(R/'frame-unloaded.json').read_text(),next='Reduce the measured rounded frame chain to at most 512 B preserving native semantics.')
        run(['bash',str(C/'wt.sh'),'drop','atetframe338'],'drop.log');return
    if not (R/'candidate-comparisons.json').exists():run(['python3',str(R/'prepare-candidate.py')],'prepare.log')
    record=json.loads((R/'candidate-comparisons.json').read_text())[0]
    if record['claim_exit']==1 and record['comparison'].startswith('different:'):
        ready(R/'atetframe338-001-result.tar.gz')
        if not (R/'load-results.json').exists():run(['python3',str(R/'collect.py')],'collect.py.log')
        verdict=json.loads((R/'load-results.json').read_text())[0]['status']
        STATE.update(state='changed B first verdict recorded',details=(R/'post-BZEDvA.context.vlog.txt').read_text().strip())
    elif record['claim_exit']==0:
        verdict=record['retained']['verdict']
        STATE.update(state='retained verdict reused; zero loads',details=json.dumps(record))
        run(['python3',str(C/'tools/vlog.py'),record['retained']['log']],'post-BZEDvA.context.vlog.txt')
    else:
        verdict='busy' if record['claim_exit']==3 else 'same'
        STATE.update(state=verdict+'; zero loads',details=json.dumps(record))
    if (R/'post-BZEDvA.context.vlog.txt').exists():
        run(['python3',str(R/'map-verdict.py')],'map-verdict.py.log')
        run(['python3',str(R/'loop-evidence.py')],'loop-evidence.py.log')
    if verdict=='accepted':
        run(['bash',str(C/'wt.sh'),'land','atetframe338'],'land.log')
        STATE.update(state='accepted and landed',tetragon='1/1',next='Named request accepted; coordinator census records application-wide counts at landed source.')
    else:
        mapping=json.loads((R/'candidate-instruction-evidence.json').read_text()) if (R/'candidate-instruction-evidence.json').exists() else {}
        STATE['details']+='\nInstruction evidence: '+json.dumps(mapping)
        STATE['next']='Read candidate-instruction-evidence.json, candidate-loop-evidence.json and lowering-evidence.json. Compare with B93280/P0x1b70/4451218 and B94606/P0x1b70/4552149, each 65537 jumps. If changed B is refused, change the next independently carried native induction value at the measured instruction, preserving semantics/NZCV and a frame chain at most 512 B. If same, record that X9=X20+X8 emitted unchanged executable code and choose the next measured value. Busy reservations require the owner verdict, without another claim or load.'
        run(['bash',str(C/'wt.sh'),'drop','atetframe338'],'drop.log')
        STATE['state']+='; committed candidate saved and worktree removed'
    scratch=Path('/var/tmp/kprog-tmp/atetframe338')
    if scratch.exists():shutil.rmtree(scratch)

if __name__=='__main__':
    if '--snapshot' not in __import__('sys').argv:
        try:finish()
        except Exception:
            err=traceback.format_exc();(R/'completion-error.txt').write_text(err)
            STATE.update(state='continuation required',details=err[-1200:],next='Read completion-error.txt and retained outputs; resume only the first incomplete stage. Candidate f18d24b0de and its restored parents remain in the object store. Never repeat a completed claim or load.')
        finally:
            if W.exists() and (R/'generate.rc').exists() and not (R/'land.log').exists():
                try:run(['bash',str(C/'wt.sh'),'drop','atetframe338'],'drop-after-error.log')
                except Exception:pass
    runpy.run_path(str(R/'save-receipt.py'))['save'](STATE)
    if '--snapshot' not in __import__('sys').argv:
        (R/'completion.done').write_text(datetime.datetime.now(datetime.timezone.utc).isoformat()+'\n')
