# atrlimit20 result

No production commit. Tracee pair retained 0/2; accepted control 1/1 -> 1/1;
five-request group retained 1/5. Other applications untested.
One new B, one load on spark-9773: post-1Pr8DN accepted, 3324747 processed,
stack 392. bsame.py reports its executable sections and relocations differ
from atrlimit8. Guest, kernel and loader hashes are in control-identity.json.
Verification driver: c6db3ef927932077af2c9cbe7b9507c483d222f9.

post-BYpc61 failed compilation at the initial 4-GiB address-space limit
(launch error). After correcting RLIMIT_AS, post-JKA8lH's compiler exceeded
the 4-GiB resident-memory share and was terminated; aggregate sample peak
4501516 KiB. Neither target has a new B or checker verdict. Source base:
e5631e2336a148609390cc391f9228d88967ea61 plus candidate.patch from atrlimit19.
Predecessor processes were already gone; its completed outputs were preserved.

Exact next step: allocate the compiler sufficient coordinated resident memory
above the 4.29-GiB observed sample, or reduce candidate compiler memory demand.
Use /workspaces/kprog-raw/atrlimit20/{candidate.patch,requests.tsv,
generation-summary.json,generation-failures.txt,memory.tsv}. In a fresh task
worktree regenerate the two refused requests on current master, compare B
against atrlimit14 with bsame.py and load changed B once. Compare a regenerated
control against atrlimit20/gen/*post-1Pr8DN/trusted_arm64.bpf.o and retain its
accepted verdict when identical. Land only on gain without accepted loss.
The atrlimit20 worktree was dropped; no task compiler or guest remains.
