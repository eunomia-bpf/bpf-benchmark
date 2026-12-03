# aframe18: flag-setting arithmetic carries stack aliases

Candidate commit: 8b729a416e34808a5619e911e331715d8b99d237, in the active
/var/tmp/kprog-worktrees/kprog-aframe18 worktree. Production diff: one file,
8 insertions and 4 deletions. Production landed: zero. New verifier loads: zero.
Verification-tool commit: c6db3ef927932077af2c9cbe7b9507c483d222f9.
Retained named counts: Tetragon 0/33 -> 0/33; Tracee 1/16 -> 1/16.
post-NseALb remains the accepted predecessor request. Application-wide counts
come from the coordinator census.

## Completed diagnosis and candidate

The retained baseline logs were summarized with vlog.py before inspection.
Both post-3JT6pR and post-7d0EC6 are refused at B0 for a stack write at fp-592,
processed 1. baseline-context.txt preserves the short checker windows.
Neither retained B was loaded again.

Immediate ADDS/SUBS now use the existing ADD/SUB stack-alias transfer.
Their existing flag effects are preserved. A single known stack displacement
joined with external memory is shifted with its external alternative retained.
Arithmetic on multiple displacements retains widening for loop convergence.
This follows design.md's faithful target-ISA interpreter specialization.

On post-3JT6pR's proof object with SHA-256
6b6e454e6b1056e92bc27316e9cc35bffa9731f9f682878916143b2d90b7a071:

- P+0x768 ADDS shifts the concrete x24=-248 to x8=-240.
- The joined input also becomes {-240, external}; it reaches P+0x77c LDR
  with both alternatives preserved, rather than losing the stack displacement.
- The next first unknown read is P+0x7b8 LDR x8,[x2], where x2=None.
- The next first unknown payload event is P+0x998 bpf_probe_read_user:
  destination -144, length 8, source x2=None and ghost=True. The full-write
  copy analysis sets layout_unknown=True at arm64_abi.py line 427.

The diagnostic stops after those two first-unknown events; it does not measure
the final frame. No P-side defect or verifier acceptance gain is established.
alias-transfer.json and remaining-unknowns.json preserve the relevant states;
next-native-context.txt preserves the neighboring instructions and branches.
Eight direct/joined ADD, ADDS, SUB, SUBS cases and one loop-widening case pass
in check-alias.py, with outputs in alias-checks.json.

## Active generation and handoff

New B generation for post-3JT6pR and post-7d0EC6 runs serially from the
candidate worktree. Launcher PID 1547513; generation log, PID, source identity,
requests, scripts and output are under /workspaces/kprog-raw/aframe18/.
At the checkpoint the first request is compiling with clang and neither
request has a completed gen.json. No new B is available to load.
The worktree deadline is 2026-12-03T10:36:13Z; preserve it while generation runs.

All six inherited llc workers advanced CPU time by 506.74-549.70 seconds
since aframe17. Their object files remain zero bytes; checkpoint.json names
the PIDs and paths. No worker was interrupted or restarted. The existing
laptop aframe14 transfer helper ran from aframe15 and found no newly generated B.

Next: poll the existing generation without starting duplicates. Load each
completed changed B once with the retained verify tool, starting each returned
log with vlog.py. Candidate packaging and the Spark guest driver are prepared
as /workspaces/kprog-raw/aframe18/{pack-ready.py,spark-driver.py}; the aframe18
Spark guest has not been started. The inherited aframe14 helper and guest
remain the path for inherited B. If the candidate's named requests gain with
nothing accepted lost, land with wt.sh land aframe18; otherwise retain the
result and drop after generation ends. Continue the remaining alias diagnosis
from P+0x7b8 and P+0x998 in remaining-unknowns.json and next-native-context.txt.
No timing run, frozen-P edit, or checker change was made.
