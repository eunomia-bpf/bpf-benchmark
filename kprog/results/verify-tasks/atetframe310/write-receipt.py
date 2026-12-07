from pathlib import Path
import json,shutil,subprocess,sys,datetime
r=Path('/workspaces/kprog-raw/atetframe310');d=Path('/workspaces/repository/kprog/results/verify-tasks/atetframe310');d.mkdir(parents=True,exist_ok=True)
state=json.loads((r/'completion-state.json').read_text()) if (r/'completion-state.json').exists() else {}
head=(r/'source-commit.txt').read_text().strip()
text=f"""atetframe310: native word-copy lowering across alignment padding.

Production commits (candidate source):
9815b3f041 Preserve the invariant native word-copy bound at comparisons (restores b6576fdb1a on current master).
{head} Recognize alignment padding before native word-copy loops.
Design: faithful ISA interpreter specialized to P, without inserted runtime checks.
P0x19b0 initializes W9, P0x19b4 is a NOP, and P0x19b8 begins the word-copy loop. Recognition now includes alignment padding while retaining contiguous addresses and single-entry requirements. Native W wrapping, ordered accesses, architectural registers and compare flags keep their representation. Both copy loops use the existing invariant-bound ALU-copy lowering.

Prior B at b6576fdb1a: refused, 16,777,217 processed, first refusal B75235 / P0x1968, stack 472 B; most-visited B13542 / P0x19b8, 241 visits. This task loads that B zero times. Its verdict remains indexed by atetframe306.
Eight focused semantic suites pass, including four word-copy tests and 32,776 ordered-overlap/register/flag cases. Generation captures two recognized native-counter sites.

State: {state.get('state','generation in progress')}.
{state.get('details','Generation PID 1439157; preparation PID 1439945. Preparation compares the generated B with the b6576fdb1a B using bsame.py, checks the frame and consults vindex before a first load. Each generation process has a 6 GiB limit; the Spark guest has 16 GiB outside that limit.')}
Verification-tool source: {head} (kprog/verify/verify_guest.py).

Named application counts (accepted/total): BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> {state.get('tetragon','0/1')}; Tracee 0/0 -> 0/0. Application-wide counts belong to the coordinator census.
Exact next step: {state.get('next','Read prepare.done or prepare.error, then spark-relay/res/atetframe310-1.out and .rc and atetframe310-001-result.tar.gz. The completion job collects/indexes that first verdict, maps the first refusal and most-visited loop, lands only on acceptance, otherwise saves and drops the candidate worktree. If completion records an error, resume its incomplete step without reloading indexed B.')}
Raw outputs: /workspaces/kprog-raw/atetframe310/. Transfer endpoint: http://10.42.1.20:57310/.
"""
if (r/'completion.pid').exists():text+='Completion PID '+(r/'completion.pid').read_text().strip()+', deadline '+(r/'completion-deadline.txt').read_text().strip()+'.\n'
for dest in [d/'README.md',d/'result.md',r/'result.md',Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/atetframe310/result.md')]:dest.write_text(text)
for n in ['frame-evidence.json','candidate-comparisons.json','candidate-frame-measurements.json','candidate-instruction-evidence.json','candidate-loop-evidence.json','copy-lowering-evidence.json','load-results.json','completion-state.json','post-BZEDvA.bsame.txt','post-BZEDvA.claim.json','post-BZEDvA.claim.rc','post-BZEDvA.context.json','post-BZEDvA.context.vlog.txt','atetframe310-001-identity.json']:
 if (r/n).exists():shutil.copyfile(r/n,d/n)
for n in ['frame.py','prepare-candidate.py','load.py','load-server.py','collect.py','loop-evidence.py','map-verdict.py','source-map.py','prepare-after-generation.py','finalize.py','write-receipt.py']:
 if (r/n).exists():shutil.copyfile(r/n,d/n)
