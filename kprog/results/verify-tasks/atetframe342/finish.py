from pathlib import Path
import json,subprocess,time,traceback,runpy
R=Path('/workspaces/kprog-raw/atetframe342')
C=Path('/workspaces/.agent-state/kprog-lanes/coordinator')
state=dict(state='changed B reserved; Spark relay submitted',tetragon='0/1',next='Read completion-state.json and completion.done. The first incomplete step is relay execution and first load; retain the existing atetframe342 reservation and do not issue another claim or load.')
def run(args,name):
    with (R/name).open('w') as log:p=subprocess.run(args,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
    if p.returncode:raise RuntimeError(name+' exit '+str(p.returncode))
def main():
    deadline=time.time()+1800
    while not (R/'atetframe342-001-result.tar.gz').exists():
        if time.time()>deadline:raise TimeoutError('Result archive absent; inspect relay response and Spark worker before resuming the reserved first load')
        time.sleep(3)
    if not (R/'load-results.json').exists():run(['python3',str(R/'collect.py')],'collect.log')
    run(['python3',str(R/'map-verdict.py')],'map-verdict.log')
    run(['python3',str(R/'loop-evidence.py')],'loop-evidence.log')
    v=json.loads((R/'load-results.json').read_text())[0]
    state['details']=(R/'post-BZEDvA.context.vlog.txt').read_text().strip()
    if v['status']=='accepted':
        run(['bash',str(C/'wt.sh'),'land','atetframe340'],'land.log')
        state.update(state='accepted; candidate landed and worktree removed',tetragon='1/1',next='Named request accepted. The coordinator census records the landed source and application-wide totals.')
    else:
        run(['bash',str(C/'wt.sh'),'drop','atetframe340'],'drop.log')
        state.update(state='first verdict indexed; candidate saved and worktree removed',next='Read candidate-instruction-evidence.json and candidate-loop-evidence.json. Continue from the newly measured instruction and interval with full-width native semantics, NZCV and a rounded frame at most 512 B; keep this B verdict and issue no repeat load.')
try:main()
except Exception:
    error=traceback.format_exc();(R/'completion-error.txt').write_text(error)
    state.update(state='pipeline stopped; resume first incomplete step',details=error,next='Read completion-error.txt and relay/Spark logs. Preserve the current claim; collect an existing result before starting any operation. The atetframe340 worktree remains until landed or saved and dropped, with its original 3-hour TTL.')
finally:
    runpy.run_path(str(R/'save-receipt.py'))['save'](state)
    (R/'completion.done').write_text('complete\n')
