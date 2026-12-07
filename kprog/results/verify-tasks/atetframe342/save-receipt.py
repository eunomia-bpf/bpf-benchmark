from pathlib import Path
import json, subprocess, shutil, datetime
R=Path('/workspaces/kprog-raw/atetframe342')
C=Path('/workspaces/.agent-state/kprog-lanes/coordinator')
D=Path('/workspaces/repository/kprog/results/verify-tasks/atetframe342')
def save(state):
    D.mkdir(parents=True,exist_ok=True)
    (R/'completion-state.json').write_text(json.dumps(state,indent=2)+'\n')
    source=(R/'source-commit.txt').read_text().strip()
    jobs='; '.join(n+' PID '+(R/(n+'.pid')).read_text().strip() for n in ('completion','load-server') if (R/(n+'.pid')).exists())
    txt=f'''atetframe342: first verdict of the remaining-length reconstruction.

Continued the further change already committed and generated in the atetframe340 task worktree, as the task directs. Generation source: {source}; verification sources are retained in its input archive. Production f48d41c661 derives X10=X24-X8 modulo 2^64 after the native unit increment. Test correction 38d9aa56e1 matches its native addition encoding; source-opening record 5ae75f2667 names the prior task. The prior committed chain is in candidate-commits.txt. These candidate commits stay off master until acceptance.
Design sentence: a once-verified, faithful ISA interpreter specialized to the target native code (kprog/docs/design.md). The update preserves native modular arithmetic, ordered reads, exits and NZCV. Seven focused tests passed in atetframe340; the log is retained. Generation completed in 519.2 seconds. The direct frame is 472 B; the single-function rounded call chain is 480 B.

Retained predecessor f18d24b0de: refused B94715/P0x1b64, processed 3700962, map-pointer interval offset -4294967194. Its log does not report a jump count. The instruction maps to X9=X20+X8. Earlier comparison: 2e673d3b09 B93280/P0x1b70, processed 4451218, jumps 65537; atetframe322 B94606/P0x1b70, processed 4552149, jumps 65537. The predecessor evidence was read once and summarized in predecessor-verdict-evidence.json. Each B keeps its own verdict.

The current B differs from f18d24b0de in the executable section and relocations. The verdict index claim reserved its first load for atetframe342. No predecessor or accepted request was generated or reloaded. The relay request is spark-relay/req/atetframe342-1.sh, selecting spark1 and a 16 GiB guest; it downloads from the measured pod address 10.42.1.20. Raw output: {R}. Spark output: /home/yunwei37/kprog-verify/atetframe342.

State: {state['state']}
{state.get('details','')}
Named counts before -> after: Tetragon 0/1 -> {state.get('tetragon','0/1')}; BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0 in this task. Application-wide counts come from the coordinator census.
Next: {state['next']}
Jobs: {jobs}. Completion expects the relay response and result archive within 30 minutes of 15:26Z. Read completion-state.json and completion.done before continuing. The detached driver indexes an actual load once, maps its result, then lands the atetframe340 candidate on acceptance or saves and drops that worktree on refusal. A timeout keeps the reservation and records the first incomplete step.
'''
    for p in (D/'README.md',D/'result.md',C/'cx/atetframe342/result.md',C/'cxc/atetframe342/result.md'):
        p.parent.mkdir(parents=True,exist_ok=True);p.write_text(txt)
    for p in R.iterdir():
        if p.is_file() and (p.suffix in ('.py','.json','.tsv') or p.name in ('source-commit.txt','candidate-commits.txt','focused-tests.log','post-BZEDvA.bsame.txt','post-BZEDvA.context.vlog.txt','completion-error.txt','land.log','drop.log')):
            shutil.copyfile(p,D/p.name)
    archive=R/'atetframe342-001-result.tar.gz'
    if archive.exists() and (R/'load-results.json').exists():shutil.copyfile(archive,D/'candidate-verdicts.tar.gz')
    (R/'receipt-message.txt').write_text('Record remaining-length candidate comparison and first-verdict progress\n')
    paths=[str(p.relative_to('/workspaces/repository')) for p in sorted(D.iterdir()) if p.is_file()]
    with (R/'receipt-commit.log').open('w') as log:
        p=subprocess.run(['bash',str(C/'csub/commit.sh'),'atetframe342',str(R/'receipt-message.txt'),*paths],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
    if p.returncode not in (0,2,3):raise RuntimeError('Receipt commit exit '+str(p.returncode))
    print('Receipt:',state['state'])
if __name__=='__main__':save(json.loads((R/'completion-state.json').read_text()))
