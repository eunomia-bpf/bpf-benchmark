from pathlib import Path
import json, subprocess, shutil, datetime
R=Path('/workspaces/kprog-raw/atetframe359');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator');D=Path('/workspaces/repository/kprog/results/verify-tasks/atetframe359')
def save(state,next_step):
 D.mkdir(parents=True,exist_ok=True)
 jobs={}
 for p in R.glob('*.pid'):
  pid=p.read_text().strip();stat=Path('/proc')/pid/'stat'
  if stat.exists() and stat.read_text().split()[2]!='Z':jobs[p.stem]=pid
 st=dict(state=state,next=next_step,jobs=jobs,updated=datetime.datetime.now(datetime.timezone.utc).isoformat());(R/'completion-state.json').write_text(json.dumps(st,indent=2)+'\n')
 landed=(R/'next-landed.txt').exists();after='1/1' if landed else '0/1'
 lines=['atetframe359: numeric stack-release group positions.','',f'State: {state}.','',
 'Completed capture from atetframe357 was read; no new diagnostic capture was submitted. The three heaviest captured loop heads are B78985/P0x195c (686 visits), B78699/P0x1950 (680 visits), and B78001/P0x1a60 (5 visits). At each of the first two heads R1 takes ten exact values 8,16,24,32,40,48,56,64,72,80. At the third head R1 has zero and two scalar identities; R2 has three scalar identities with interval 4..4092. Stack fp-168 has three printed forms, fp-176 three scalar identities, and fp-192 five scalar identities with interval 0..0xfff7. Annotation omissions are not reconstructed.','',
 'The hot heads belong to helper-clobber stack release. The old lowering carries an eight-byte group cursor around the latch. The candidate reconstructs each exact cursor as clipped_first + 8*numeric_position, with ceil((clipped_end-clipped_first)/8) groups. Clipping, each ordered byte environment read, tag clearing, native registers, exits and NZCV retain their semantics. The native branch of the iterator uses an ordinary for loop.','',
 'Production commits: ecdaf2b049 opens the two paths with capture evidence; 77f7336f63 enumerates released stack groups with exact numeric positions. The preceding 17 saved commits from fd22f18c50 were restored onto current master. Design: validation step 2 specializes the faithful interpreter into B for stock checking.','',
 'The two existing stack-release tests passed, now compiling and executing both iterator branches. They compare bytes, the complete ordered environment-read sequence and tag results for clipped intervals, arbitrary endpoints and signed wraparound edges. Only post-BZEDvA is generated; CPUs 8-19, one generation process, generation-only 6 GiB limit. Loads use a 16 GiB Spark guest outside that limit. Verification-tool commit: '+(R/'verification-tool-commit.txt').read_text().strip()+'.','',
 'Retained B at 0a6b92a808 remains refused: processed 16777217; first refusal B83381/P0x196c; direct frame 488 B; rounded chain 512 B. Every indexed verdict stays with its B.']
 if (R/'next-decision.json').exists():
  d=json.loads((R/'next-decision.json').read_text());lines.append('Candidate decision: '+json.dumps({k:d.get(k) for k in ['state','comparison','claim_exit','frame']})+'.')
 if (R/'next-instruction-evidence.json').exists():
  e=json.loads((R/'next-instruction-evidence.json').read_text());i=e.get('first_refusal') or {};lines.append(f"New B: {e['status']}; processed {e.get('processed')}; first refusal B{i.get('B')}/P{i.get('P')}; frame {e.get('direct_frame')} B; rounded chain {e.get('rounded_call_chain')} B.")
 lines.extend(['',f'Named counts before -> after: Tetragon 0/1 -> {after}; BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. Application totals belong to the coordinator census.','',f'Background PIDs: {json.dumps(jobs)}. Generation started about 20:35Z. Expected generation and first-load completion within 20 minutes of that start (estimate). Outputs: /workspaces/kprog-raw/atetframe359/gen, next-decision.json, next-frame-chain.json, next-instruction-evidence.json, next-completion.done. Transfer address and port: next-transfer.json.','', 'Exact next step: '+next_step,'','Blockers: no external blocker recorded. Incomplete steps and live processes are listed above.'])
 text='\n'.join(lines)+'\n'
 for p in [R/'result.md',C/'cx/atetframe359/result.md',D/'README.md']:p.write_text(text)
 names=['completion-state.json','capture-analysis.json','loop-head-evidence.json','instruction-evidence.json','focused-tests.log','source-commit.txt','verification-tool-commit.txt','restored-commits.txt','generate.sh','generate.pid','generate.rc','next-completion.pid','next-transfer.json','next-decision.json','next-frame-chain.json','next.bsame.txt','next.claim.json','next.claim.rc','next.context.json','next-instruction-evidence.json','next-load-results.json','next-vlog.txt','next-landed.txt','next-land.log','next-drop.log','next-source-pc-map.json','next-error.txt','prepare-next.py','collect-next.py','load-next.py','next-server.py','finish-next.py','save-final.py']
 for name in names:
  if (R/name).exists():shutil.copyfile(R/name,D/name)
 (R/'receipt-message.txt').write_text('Record measured stack release cursor and numeric group lowering\n')
 files=sorted(str(p.relative_to('/workspaces/repository')) for p in D.iterdir() if p.is_file())
 with (R/'receipt-commit.log').open('a') as log:p=subprocess.run(['bash',str(C/'csub/commit.sh'),'atetframe359',str(R/'receipt-message.txt'),*files],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
 if p.returncode:raise RuntimeError('receipt commit exit '+str(p.returncode))
if __name__=='__main__':save('candidate committed; generation running','Read next-completion.done and completion-state.json after the existing pipeline exits. It records frames and bsame by printed word, reuses retained verdicts, loads one reserved changed B once, and lands an accepted change or saves and removes the candidate worktree. If next-error.txt exists, resume the first incomplete step only. Do not regenerate or repeat a completed load.')
