from pathlib import Path
import json, subprocess, shutil, datetime
R=Path('/workspaces/kprog-raw/atetframe349');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator');D=Path('/workspaces/repository/kprog/results/verify-tasks/atetframe349')
def save(state,next_step):
 D.mkdir(parents=True,exist_ok=True)
 jobs={}
 for p in R.glob('*.pid'):
  pid=p.read_text().strip();stat=Path('/proc')/pid/'stat'
  if stat.exists() and stat.read_text().split()[2]!='Z':jobs[p.stem]=pid
 st=dict(state=state,next=next_step,jobs=jobs,updated=datetime.datetime.now(datetime.timezone.utc).isoformat());(R/'completion-state.json').write_text(json.dumps(st,indent=2)+'\n')
 landed=(R/'next-landed.txt').exists();after='1/1' if landed else '0/1'
 lines=['atetframe349: post-BZEDvA packed tag bit selection.','',f'State: {state}.','',
 'Retained candidate bf1bb7de70 was refused at B68513/P0x1974 after 16777217 processed instructions, direct frame 488 B and rounded chain 512 B. The native instruction is LDP X30, X25, [SP,#16]. B68513 tests R2==0; the retained trace has R2=4 after masking the selected nibble position. B68511 copies R4 to R3 and B68512 shifts R3 by four. This is a conditional selection of a packed tag nibble. This instruction is the processing-limit endpoint; its retained trace does not establish its fraction of total state growth. The earlier f48d41c661 B remains refused at B94770/P0x1b70 after 4584887 processed instructions and 65537 jumps, with a 480 B rounded chain. Every verdict stays with its B.','',
 'Production candidate 0a6b92a808: Keep packed tag bit selection as full-width scalar arithmetic. Restore the saved candidate chain while preserving current master changes. Retain the exact XOR/AND/XOR expression through target instruction selection with early-clobber register constraints. All native values, tag nibbles, reads and writes, exits and NZCV are preserved. The commit follows the faithful specialized interpreter sentence in kprog/docs/design.md.','',
 'Focused test passed: packed reads and writes at capacities 32,64,128,256,512,1024 bytes; emitted target selector evaluated over 343 full-width operand combinations. The same test checks target fixed shifts. Generation names only post-BZEDvA, uses the task worktree gen.py, CPUs 8-19 and a generation-only 6 GiB limit. Loads use a 16 GiB Spark guest outside that limit.','']
 if (R/'next-decision.json').exists():
  d=json.loads((R/'next-decision.json').read_text());lines.append('Candidate decision: '+json.dumps({k:d.get(k) for k in ['state','comparison','claim_exit','frame']})+'.')
 if (R/'next-instruction-evidence.json').exists():
  e=json.loads((R/'next-instruction-evidence.json').read_text());ins=e.get('first_refusal') or {};lines.append(f"New B: {e['status']}; first refusal B{ins.get('B')}/P{ins.get('P')}; processed {e.get('processed')}; jumps {e.get('jumps')}; frame {e.get('direct_frame')} B; rounded chain {e.get('rounded_call_chain')} B.")
 lines.extend(['',f'Named counts before -> after: Tetragon 0/1 -> {after}; BCC, Cilium, Katran, OTel, Tracee each 0/0 -> 0/0. Application totals belong to the coordinator census.','',f'Background PIDs: {json.dumps(jobs)}. Generation began around 16:39Z; expected generation completion around 16:50Z and first-load completion around 16:55Z. Raw generation: /workspaces/kprog-raw/atetframe349/gen. Pipeline state: completion-state.json; done marker: next-completion.done.','', 'Next: '+next_step,'','Blockers: none recorded; pending operations and their exact next step are above.'])
 text='\n'.join(lines)+'\n'
 for p in [R/'result.md',C/'cx/atetframe349/result.md',D/'README.md']:p.write_text(text)
 names=['completion-state.json','instruction-evidence.json','focused-tests.log','source-commit.txt','restored-commits.txt','generate.sh','generate.pid','generate.rc','next-completion.pid','next-transfer.json','next-decision.json','next-frame-chain.json','next.bsame.txt','next.claim.json','next.claim.rc','next.context.json','next-instruction-evidence.json','next-load-results.json','next-vlog.txt','next-landed.txt','next-land.log','next-drop.log','next-source-pc-map.json','prepare-next.py','collect-next.py','load-next.py','next-server.py','finish-next.py','save-final.py']
 for name in names:
  if (R/name).exists():shutil.copyfile(R/name,D/name)
 (R/'receipt-final-message.txt').write_text('Record packed tag bit-selection candidate and checker continuation\n')
 files=sorted(str(p.relative_to('/workspaces/repository')) for p in D.iterdir() if p.is_file())
 with (R/'receipt-final-commit.log').open('a') as log:p=subprocess.run(['bash',str(C/'csub/commit.sh'),'atetframe349-final',str(R/'receipt-final-message.txt'),*files],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
 if p.returncode:raise RuntimeError('receipt commit exit '+str(p.returncode))
if __name__=='__main__':save('production candidate committed; generation running','Read next-completion.done and completion-state.json once the existing pipeline exits. It records frames, compares with bsame by its printed word, reuses retained verdicts, and loads only a reserved changed B once. It lands an accepted candidate or saves and removes a refused worktree. On refusal continue from next-instruction-evidence.json and next-decision.json; issue no repeated claim or load. If next-error.txt exists, resume only the incomplete step.')
