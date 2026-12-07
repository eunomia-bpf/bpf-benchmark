from pathlib import Path
import datetime,json,shutil,subprocess
R=Path('/workspaces/kprog-raw/atetframe363')
C=Path('/workspaces/.agent-state/kprog-lanes/coordinator')
D=Path('/workspaces/repository/kprog/results/verify-tasks/atetframe363')

def save(state,next_step):
    D.mkdir(parents=True,exist_ok=True)
    jobs={}
    for p in R.glob('*.pid'):
        pid=p.read_text().strip(); stat=Path('/proc')/pid/'stat'
        if stat.exists() and stat.read_text().split()[2]!='Z': jobs[p.stem]=pid
    st=dict(state=state,next=next_step,jobs=jobs,updated=datetime.datetime.now(datetime.timezone.utc).isoformat())
    (R/'completion-state.json').write_text(json.dumps(st,indent=2)+'\n')
    landed=(R/'next-landed.txt').exists(); after='1/1' if landed else '0/1'
    lines=['atetframe363: bounded scalar stack-release group induction.','',
      'State: '+state+'.','',
      'Read the completed atetframe361 capture; zero new captures. Release sites P0x1950 and P0x195c remain present, with 21052 and 18673 captured visits. The three heaviest loop targets are B83564/P0x1950 (308 visits), B83954/P0x195c (284), and B83559/P0x1950 (154). These are negative-jump targets ranked within the retained capture buffer; presence in that set alone does not establish a natural loop.','',
      'At B83564, R10 has 83 printed forms and R0 84, which normalize to fp0 and zero after reference IDs are removed. At B83954, R10 has 71 forms and R0 72, again fp0 and zero. At B83559, R0 has 154 iterator-memory identity forms and R1 83 printed scalar forms with interval 0..0xffffffff. No differing stack slots were printed. The capture records annotations at the target or preceding state record; omitted values are not reconstructed.','',
      'Restored the saved 19-commit chain onto current master. Production commits: 65ad812f1a opens the two paths with the measured evidence; b5a19a86aa replaces numeric iterator references with bounded scalar group induction. Clipped endpoints bound the count by ceil(STACK_BYTES/8). The ordered byte reads, clipping, tag clearing, native registers, exits and NZCV retain their semantics. Design validation step 2 specializes the faithful interpreter into B for stock checking. Both existing stack-release byte-semantics tests pass.','',
      'Generate only post-BZEDvA, with one process on CPUs 8-19 under the generation-only 6 GiB limit. Compare against the retained 77f7336f63 B by bsame.py printed word, then use vindex claim. Only a changed B reserved by this call is loaded, once, with a 16 GiB Spark guest outside that limit and a rounded call chain at most 512 B. Verification-tool commit: '+(R/'verification-tool-commit.txt').read_text().strip()+'.','',
      'Retained B at 77f7336f63 remains refused: processed 16777217, first refusal B89571/P0x1974, direct and rounded frames 416 B.']
    if (R/'next-decision.json').exists():
        d=json.loads((R/'next-decision.json').read_text())
        lines.append('Candidate: '+json.dumps({k:d.get(k) for k in ['state','comparison','claim_exit','frame']})+'.')
    if (R/'next-instruction-evidence.json').exists():
        e=json.loads((R/'next-instruction-evidence.json').read_text()); i=e.get('first_refusal') or {}
        lines.append(f"New B at {e['source_commit']}: {e['status']}; processed {e.get('processed')}; first refusal B{i.get('B')}/P{i.get('P')}; frame {e.get('direct_frame')} B; rounded chain {e.get('rounded_call_chain')} B.")
    lines.extend(['',f'Named counts before -> after: Tetragon 0/1 -> {after}; BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. Application totals remain with the coordinator census.','',
      'Background PIDs: '+json.dumps(jobs)+'. Expected generation and load finish by approximately 21:35Z on 2026-12-07 (estimate). Raw output: /workspaces/kprog-raw/atetframe363; completion is next-completion.done, next-decision.json and next-instruction-evidence.json. Remote output: /home/yunwei37/kprog-verify/atetframe363-next; relay request atetframe363-2.sh. Transfer address is recorded in transfer.json.','',
      'Exact next step: '+next_step,'','Blockers: no external blocker recorded; any incomplete step and live process is recorded above.'])
    text='\n'.join(lines)+'\n'
    for p in [R/'result.md',C/'cx/atetframe363/result.md',D/'README.md',D/'result.md']: p.write_text(text)
    names=['instruction-evidence.json','focused-tests.log','source-commit.txt','verification-tool-commit.txt','restored-commits.txt','completion-state.json','generate.sh','generate.pid','generate.rc','next-completion.pid','transfer.json','next-decision.json','next-frame-chain.json','next.bsame.txt','next.claim.json','next.claim.rc','next.context.json','next-instruction-evidence.json','next-load-results.json','next-vlog.txt','next-landed.txt','next-land.log','next-drop.log','next-source-pc-map.json','next-error.txt','prepare-next.py','collect-next.py','load-next.py','next-server.py','finish-next.py','save-final.py']
    for name in names:
        if (R/name).exists(): shutil.copyfile(R/name,D/name)
    (R/'receipt-message.txt').write_text('Record captured release reference forms and scalar group lowering\n')
    files=sorted(str(p.relative_to('/workspaces/repository')) for p in D.iterdir() if p.is_file())
    with (R/'receipt-commit.log').open('a') as log:
        p=subprocess.run(['bash',str(C/'csub/commit.sh'),'atetframe363',str(R/'receipt-message.txt'),*files],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
    if p.returncode: raise RuntimeError('receipt commit exit '+str(p.returncode))

if __name__=='__main__':
    save('candidate committed; generation and completion driver running','Read next-completion.done and completion-state.json after the existing driver exits. The driver records frames, compares B by the printed word, stops at retained or busy claims, loads a reserved changed B once, and lands a gain or saves and removes the worktree. If next-error.txt exists, resume only its first incomplete step using the existing B, claim and load output. Do not regenerate or repeat completed loads.')
