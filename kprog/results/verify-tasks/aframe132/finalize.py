from pathlib import Path
import subprocess,json,shutil,fcntl,datetime
R=Path('/workspaces/kprog-raw/aframe132');M=Path('/workspaces/repository');task='aframe132'
def read(n,default='pending'):
 p=R/n
 return p.read_text().strip() if p.exists() else default
with (R/'receipt.lock').open('a') as lock:
 fcntl.flock(lock,fcntl.LOCK_EX)
 source=json.loads(read('candidate.json'))['source_commit']
 load=json.loads(read('load-summary.json')) if (R/'load-summary.json').exists() else None
 claim=json.loads(read('claim.json')) if (R/'claim.json').exists() else {}
 verdict=load['result']['status'] if load else claim.get('verdict','pending')
 if read('bsame.txt').startswith('same'):verdict='refused (same retained B)'
 land=read('worktree-land.rc','none');drop=read('worktree-drop.rc','none')
 accepted=verdict=='accepted' and land=='0'
 after='1 accepted / 0 refused' if accepted else '0 accepted / 1 refused'
 stages={n:read(n) for n in ['generation.rc','bsame.txt','claim.rc','load-next.rc','postprocess.done','worktree-land.rc','worktree-drop.rc']}
 pids={n:read(n+'.pid','not started') for n in ['generation','pipeline','load-server']}
 if accepted:next_step='Incorporate the landed acceptance into the coordinator census; this named problem is complete.'
 elif verdict=='pending':next_step='Read generation.rc, load-next.rc, claim.json, postprocess.done and worktree action logs. The detached pipeline compares against the retained aframe129 B, skips same/retained/busy keys and queues one Spark load only for a reserved changed B. Its postprocessor adds the verdict and lands an acceptance or saves and drops a refusal. Resume only the first incomplete stage after its process exits; preserve any existing claim and completed load.'
 else:next_step='Read the indexed candidate verdict and its first refusal instruction. Compare the generated copy-tail masks against the retained B at P0x3318/P0x332c. If the processing limit remains, select the next lowering from these measured sites; preserve every native effect. Recreate any saved candidate only through wt.sh. Do not reload this B.'
 text=f"""aframe132: completed mask-state analysis and candidate lowering

Request: arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY (Tracee).
Named cohort before: 0 accepted / 1 refused. After: {after}.
Other applications: zero generations and loads; application totals stay with the coordinator census.
Retained B at 1a379a3ce081b0a13fb99e560e83b1e1b8ab7971 keeps its indexed refusal: 16,777,217 processed instructions, 440-byte stack, first refusal B14381 / P0x21d0.

The existing aframe131 rotating capture identifies a read-fault observation at P0x36d4: B19067/B19069 read the unspecified input and B19070 branches on that value before the kernel read. P0x36fc has the corresponding observation at B19117. These scalar-read samples share interval bounds after identity normalization; this session preserves their fault behavior.
At P0x3318 the generic indexed halfword store emits packed-tag mask branches B25942/B25948/B25954/B25958/B25961. Each has 172 captured visits. The set-minus-one fallthrough has 60 visits at B25955 and 112 at B25959; their common successors each have 172. P0x332c has the analogous B26201 mask branch (199 visits; 96 visits at its set-minus-one fallthrough). These are measured branch repetitions in the captured buffer, not a sole-cause claim for the processing limit.

Candidate {source} restores the aframe131 saved induction, copy-tail and tag-update chain and preserves the completed zero mask through instruction selection with an empty register constraint. The mask remains UINT64_MAX exactly for zero and zero otherwise. It adds no memory effect, runtime refusal or condition. This follows design.md's faithful ISA interpreter and pure translation. The existing saved chain remains part of this candidate and has not been landed independently.
The focused clang-18 BPF compile changes one conditional branch to zero. Arithmetic equality passed 4,224 values, including small indices and full-width boundary values. The ordered native copy-tail model passed 3,168 cases covering byte outcomes, overlapping memory, registers, flags and fallback behavior. Python compilation and git whitespace checks passed.

Source and verification-code commit: {source}.
Candidate verdict: {verdict}. Land exit: {land}. Drop exit: {drop}.
Stage records: {json.dumps(stages,sort_keys=True)}.
{read('verdict-summary.txt','')}

Raw output: /workspaces/kprog-raw/aframe132. Workspace PIDs: {json.dumps(pids,sort_keys=True)}.
Candidate Spark path: /home/yunwei37/kprog-verify/aframe132-load; relay request aframe132-1.sh; transfer port 19732. Spark driver PID is recorded by relay res/aframe132-1.out; guest PID is written to that Spark path's guest.pid.
Expected pipeline completion: approximately 2026-12-06T01:55Z (estimate). Worktree TTL ends approximately 2026-12-06T04:32Z; the pipeline owns its land/drop action. The generation process alone has the 6 GB limit.

Exact next step: {next_step}
Blocker: {'none' if accepted else 'the named request has no landed acceptance; its current stage is recorded above'}.
"""
 (R/'result.md').write_text(text)
 for base in ['cx','cxc']:
  d=Path('/workspaces/.agent-state/kprog-lanes/coordinator')/base/task
  d.mkdir(exist_ok=True,parents=True);(d/'result.md').write_text(text)
 D=M/'kprog/results/verify-tasks'/task;D.mkdir(exist_ok=True,parents=True)
 (D/'README.md').write_text(text);(D/'result.md').write_text(text)
 (D/'counts.tsv').write_text('application\tbefore_accepted\tbefore_refused\tafter_accepted\tafter_refused\ntracee\t0\t1\t'+('1\t0' if accepted else '0\t1')+'\n')
 names=['candidate.json','mask-check.json','check-summary.json','state-split-evidence.json','branch-visits.json','check-tail.py','capture-evidence.py','before.c','after.c','before.asm','after.asm','generate.sh','load-next.py','load-driver.template.py','load-server.py','package.py','postprocess.py','after-generation.py','finalize.py','bsame.txt','claim.json','claim.rc','index-add.json','load-summary.json']
 for n in names:
  if (R/n).exists():shutil.copy2(R/n,D/n)
 if (R/'result').exists():
  for p in (R/'result').iterdir():
   if p.is_file():shutil.copy2(p,D/p.name)
 msg=R/'receipt-message.txt';msg.write_text('Record arm64 packed-tag mask lowering and verification stage\n')
 paths=sorted(str(p.relative_to(M)) for p in D.iterdir() if p.is_file())
 with (R/'receipt-commit.log').open('a') as log:
  p=subprocess.run(['bash','/workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh',task,str(msg),*paths],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
 if p.returncode not in (0,2):raise RuntimeError('receipt commit exit '+str(p.returncode))
 print('receipt',verdict,'land',land,'drop',drop,flush=True)
