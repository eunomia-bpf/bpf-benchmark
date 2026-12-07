from pathlib import Path
import json, subprocess, shutil
R=Path('/workspaces/kprog-raw/atetframe296')
C=Path('/workspaces/.agent-state/kprog-lanes/coordinator')
S=Path('/workspaces/repository/kprog/results/verify-tasks/atetframe296')
S.mkdir(parents=True,exist_ok=True)
def readj(name, default):
 p=R/name
 return json.loads(p.read_text()) if p.exists() else default
state=readj('complete.json',dict(state='generation-in-progress',accepted=False,error=None))
commit=(R/'source-commit.txt').read_text().strip()
loads=readj('load-results.json',[]); comparisons=readj('candidate-comparisons.json',[])
frame=readj('frame-evidence.json',{});landed=state['state']=='landed';after=int(landed and state.get('accepted',False))
active={}
for p in R.glob('*.pid'):
 pid=p.read_text().strip()
 if (Path('/proc')/pid).exists():active[p.stem]=pid
if landed:
 next_step='Update the coordinator census from the recorded landed acceptance.'
elif loads:
 next_step='Read candidate-loop-evidence.json and the indexed verdict at '+commit+'. Change only the measured most-visited loop or frame cause, generate post-BZEDvA from a fresh task worktree, compare with this retained B, and load a changed reserved B once. The current B keeps its verdict.'
elif state['state']=='generation-in-progress':
 next_step='Read complete.json and the completion receipt after the detached generation/comparison/load pipeline finishes. It compares with retained B at 9c027358b2, claims the context, loads only a changed reserved B once in a 16 GiB Spark guest, indexes the verdict and records loop instruction evidence. It lands on named acceptance or saves and drops the worktree.'
else:
 next_step='Read completion-error.txt and frame-evidence.json, restore saved candidate '+commit+' in a fresh task worktree, and address the recorded generation, frame or transfer fault. Existing verdicts and reservations remain in force.'
counts='BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> '+str(after)+'/1; Tracee 0/0 -> 0/0.'
text=f'''atetframe296: retain native word-copy induction and its invariant bound.

Production candidate chain:
8a02f96a8e753fc0b142d655f9cb76c7c938a0ee — Retain native word-copy counter and invariant bound through lowering.
56f81a11b87add68a6ee33b93cd0d1fb600598ca — Dispatch native copy lowering through the arm64 ISA module.
2dd8bc3f028f8affcc7f849010e90a53a7b0dc05 — Use native W induction for recognized word-copy loops.
Final generation source: {commit}.
The chain restores saved 9c027358b2 onto the task's master base. The production dispatch now takes the ISA module and recognizes the single-entry word-copy sequence. Lowering captures the unmodified W bound once, derives the two addresses from their bases and the native counter, computes the original modulo-32-bit lookahead and keeps the bound across the loop latch through tied register operands. Native ordered accesses, final W8/W9 values and NZCV are retained. No source guard or iteration cap is added.
Design basis: kprog/docs/design.md specifies a faithful ISA interpreter specialized to P and checked by the standard static checker.
Validation: the production-dispatch regression and exhaustive 32776 ordered-overlap cases check memory, registers and comparison operands. Focused restored-chain tests are in focused-tests-final.log. The 19 existing x86-specific shaping definitions are unchanged from the task base. Earlier test import failures and two generations stopped before B are preserved with their logs; neither generation was claimed or loaded.
Retained predecessor: B at 9c027358b2 refused at the processing limit after 16777217 processed instructions; frame 472 B; most-visited observed loop B13429-B13443 / P0x1984-P0x1994, 180 visits. It was not loaded again.

State: {state['state']}; error: {state.get('error')}.
New B frame: {json.dumps({k:frame.get(k) for k in ('instructions','deepest_direct_access','first_beyond_512','native_counter_sites')})}.
Comparisons and claims: {json.dumps(comparisons)}.
New verdicts: {json.dumps([dict(status=v['status'],log=v['log']) for v in loads])}.
First refusal and loop mappings are retained in candidate-instruction-evidence.json and candidate-loop-evidence.json after collection. Verification-tool commit is named in candidate-comparisons.json.

Named counts before -> after:
{counts}
Application totals remain with the coordinator census. Candidate acceptance counts after landing.

Exact next step: {next_step}
Background PIDs: {json.dumps(active)}.
Expected finish: generation normally completes within ten minutes of launch; a reserved Spark load follows within 5–15 minutes. Detached completion has a 25-minute deadline and writes /workspaces/kprog-raw/atetframe296/complete.json and updates this result.md.
Raw output: /workspaces/kprog-raw/atetframe296.
Worktree: /var/tmp/kprog-worktrees/kprog-atetframe296; completion lands or saves and drops it within its three-hour TTL.
Blockers: {state.get('error') or ('none' if landed else 'named request has no landed acceptance')}.
'''
for p in [R/'result.md',S/'README.md',S/'result.md',C/'cx/atetframe296/result.md']:p.write_text(text)
names=['source-commit.txt','definition-scope.json','copy-tests.log','focused-tests.log','focused-tests-fixed.log','focused-tests-final.log','native-counter-tests.log','dispatch-tests.log','initial-generation-stopped.txt','numeric-generation-stopped.txt','frame-evidence.json','candidate-frame-measurements.json','candidate-comparisons.json','candidate-instruction-evidence.json','candidate-loop-evidence.json','load-results.json','complete.json','atetframe296-001-identity.json','source-pc-map.json','completion.py','prepare-candidate.py','frame.py','collect.py','map-verdict.py','loop-evidence.py','load.py','load-server.py','generate.sh','report.py']
for name in names:
 p=R/name
 if p.exists():shutil.copyfile(p,S/name)
for p in (R/'results').glob('**/*'):
 if p.is_file() and p.suffix in ('.gz','.json') and p.stat().st_size<20_000_000:shutil.copyfile(p,S/p.name)
for p in R.glob('*.vlog.txt'):shutil.copyfile(p,S/p.name)
(S/'counts.tsv').write_text('application\taccepted_before\ttotal\taccepted_after\n'+''.join(f'{a}\t0\t{int(a=="Tetragon")}\t{int(a=="Tetragon")*after}\n' for a in ['BCC','Cilium','Katran','OTel','Tetragon','Tracee']))
paths=[str(p.relative_to('/workspaces/repository')) for p in S.iterdir() if p.is_file()]
message=R/'receipt-message.txt';message.write_text('Record native arm64 copy-counter lowering and verification status\n')
with (R/'receipt-commit.log').open('w') as log:q=subprocess.run(['bash',str(C/'csub/commit.sh'),'atetframe296',str(message),*paths],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
assert q.returncode==0,(R/'receipt-commit.log').read_text()[-2000:]
(R/'receipt-head.txt').write_text(subprocess.check_output(['git','-C','/workspaces/repository','rev-parse','HEAD'],stdin=subprocess.DEVNULL,text=True))
print('Receipt committed; state',state['state'])
