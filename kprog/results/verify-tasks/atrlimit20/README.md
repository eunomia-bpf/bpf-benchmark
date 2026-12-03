# Arm64 Tracee read-assembly candidate generation and control load

Generation base: e5631e2336a148609390cc391f9228d88967ea61 with candidate.patch
from atrlimit19 applied. This base includes the MIR debug-location emission
fix 2261e4706e. Generation and guest verification driver commit:
c6db3ef927932077af2c9cbe7b9507c483d222f9. Raw records:
/workspaces/kprog-raw/atrlimit20/. Production changes landed: zero.

| Application | Scope | Before accepted | After accepted |
|---|---|---:|---:|
| Tracee | post-BYpc61 and post-JKA8lH, retained verdicts | 0/2 | 0/2 |
| Tracee | post-1Pr8DN, newly generated B loaded once | 1/1 | 1/1 |
| Tracee | five-request exploration-limit group, retained remainder | 1/5 | 1/5 |

Other applications were untested. No application census or timing ran.
The pair has no newly generated B and no new checker verdict. Their retained
atrlimit14 logs both report refusal at B120363 after 16777217 processed
instructions, stack 440. The current vlog.py summaries are retained.

post-1Pr8DN differs from its accepted atrlimit8 B under bsame.py. The new B
was loaded once on spark-9773 and accepted: 3324747 processed instructions,
392-byte verifier stack. The prior accepted run remains 8823508 processed
instructions and stack 432. control-identity.json records the kernel, loader
and guest-script hashes. The guest shut down after this load.

## Generation outcomes

The predecessor batch had completed all three objects when inspected; none
of its recorded processes remained. Its logs and worktree were preserved.
This session created atrlimit20 on current master and applied its saved patch.
One worker ran on CPUs 18-19. The first request, post-BYpc61, failed in clang
frontend optimization with LLVM ERROR: out of memory after 283.9 seconds.
The initial 4194304-KiB RLIMIT_AS caused that failure; it bounded virtual
address space rather than resident memory. This was a session launch error,
not a checker refusal or a P-side diagnosis.

The active descendants and batch then received a 16-GiB address-space limit,
and their aggregate resident memory was monitored once per second. The
post-JKA8lH compiler was terminated at the task's memory boundary. The sampled
aggregate peak was 4501516 KiB, about 4.29 GiB. memory.tsv and generation.log
retain the samples, termination and command status. The third request generated
successfully. generation-summary.json records all generation durations and
source identities. The task's 4-GiB share blocks completing the pair with this
candidate in the current session.

The saved candidate preserves private stack tags across read assembly, makes
empty address-opacity assembly pure, and retains bpf_task_pt_regs nonalias
classification. Its design basis is compilation pipeline step 2: specialize
the faithful interpreter to P, compile B, and submit B to the stock verifier.
The candidate remains unlanded; the pair's acceptance is unmeasured.

## Exact continuation

Start from candidate.patch, generation-failures.txt, memory.tsv,
generation-summary.json and requests.tsv in the raw directory. Provide a
coordinated compiler memory allocation above the observed 4.29-GiB sample,
or reduce the candidate's compiler memory demand while preserving semantics.
Create the next task worktree on current master, apply the saved candidate,
and regenerate post-BYpc61 and post-JKA8lH. Compare each B with the atrlimit14
retained B using bsame.py before its one load. post-1Pr8DN's accepted candidate
object remains under gen/; compare any regenerated control with it and keep
its verdict if identical. Land only after a gain with no accepted request lost.
No P-side classification was established. The atrlimit20 worktree was dropped
with its patch saved; raw B and logs remain on the PVC.
