from pathlib import Path
import json, subprocess, shutil
R=Path('/workspaces/kprog-raw/atetframe338')
C=Path('/workspaces/.agent-state/kprog-lanes/coordinator')
D=Path('/workspaces/repository/kprog/results/verify-tasks/atetframe338')

def save(state):
    D.mkdir(parents=True,exist_ok=True)
    (R/'completion-state.json').write_text(json.dumps(state,indent=2)+'\n')
    source=(R/'source-commit.txt').read_text().strip()
    jobs='; '.join(n+' PID '+(R/(n+'.pid')).read_text().strip() for n in ('generate','completion','load-server') if (R/(n+'.pid')).exists())
    text=f'''atetframe338: reconstruct the native byte-search pointer from base and position.

Candidate source and verification-tool commit: {source}.
Production change: X9=X20+X8 modulo 2^64 after the existing X8 update at P0x1b64. Single entry initializes X9=X20 and X8=0; the recognized inner comparison preserves them. Native read order, full-width arithmetic, exits and NZCV are preserved.
Design sentence: a faithful ISA interpreter specialized to the target program (kprog/docs/design.md).
Seven focused tests pass, including modular pointer update equivalence and ordered byte reads/registers/NZCV on both preprocessing paths.

Predecessor 2e673d3b09 B refused at B93280 / P0x1b70, processed 4451218, jump sequence 65537, direct frame 464 B, rounded chain 480 B. The endpoint is min(X10,100). Its observed X9 map pointer advances independently at P0x1b64. Retained comparisons: atetframe322 B94606 / P0x1b70 / 4552149 processed / 65537 jumps; c0fa419b47 B94623 / P0x1b70 / 4715861 processed / 65537 jumps. Each B keeps its verdict. No predecessor claim or load was repeated.

State: {state['state']}
{state.get('details','')}
Named counts before -> after: BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> {state.get('tetragon','0/1')}; Tracee 0/0 -> 0/0. Application-wide counts come from the coordinator census.
Exact next step: {state['next']}
Jobs: {jobs}. Generation started 2026-12-07 near 14:50Z, expected near 15:01Z. Pipeline deadline near 15:25Z. Raw output: {R}/. Spark directory: /home/yunwei37/kprog-verify/atetframe338. Transfer: {(R/'transfer.json').read_text().strip()}.
The completion driver records frames, compares with the atetframe336 B, claims only different B, loads each reserved B once in a 16 GiB Spark guest, records the indexed verdict and instruction mapping, then lands on acceptance or saves and drops on refusal. A frame chain above 512 B stays unloaded. Read completion-state.json and completion.done before continuing; resume only the first incomplete stage.
'''
    for p in (D/'README.md',D/'result.md',C/'cx/atetframe338/result.md',C/'cxc/atetframe338/result.md'):
        p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text)
    for p in R.iterdir():
        if p.is_file() and (p.suffix in ('.py','.json','.tsv') or p.name in ('source-commit.txt','candidate-commits.txt','focused-tests.log','generate.sh','post-BZEDvA.context.vlog.txt','completion-error.txt','land.log','drop.log')):
            shutil.copyfile(p,D/p.name)
    archive=R/'atetframe338-001-result.tar.gz'
    if archive.exists() and (R/'load-results.json').exists():
        shutil.copyfile(archive,D/'candidate-verdicts.tar.gz')
    (R/'receipt-message.txt').write_text('Record native byte-search pointer lowering and verification progress\n')
    paths=[str(p.relative_to('/workspaces/repository')) for p in sorted(D.iterdir()) if p.is_file()]
    with (R/'receipt-commit.log').open('w') as log:
        p=subprocess.run(['bash',str(C/'csub/commit.sh'),'atetframe338',str(R/'receipt-message.txt'),*paths],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
    if p.returncode not in (0,2,3):raise RuntimeError('Receipt commit exit '+str(p.returncode))
    print('receipt state:',state['state'])

if __name__=='__main__':
    save(json.loads((R/'completion-state.json').read_text()))
