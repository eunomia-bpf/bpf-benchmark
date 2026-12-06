193b38c1b8 Preserve compact arm64 tag pairs with whole-word accesses (candidate; not landed).
Generation 2 at b02813f3c0 is identical to generation 1 for both named requests; retained refusals reused, zero loads.
Frames: Tetragon post-BZEDvA 640 -> 640 B; Tracee post-TNNfTY 380 -> 380 B.
Tracee evidence: P0x3ac8 restores X30 from stack word 40; B34381 reads an unconstrained 32-bit tag; B34419 sets the restored tag to zero; the existing return-dispatch refusal is B34685.
30 targeted tests pass, including all tag values, siblings and scalar invalidation over 15 capacities.
Named retained counts: Tetragon 0/1 -> 0/1; Tracee 1/1 -> 1/1; BCC/Cilium/Katran/OTel each 0/0 -> 0/0.
Generation PID 768608, started 08:43:54Z; expected finish 08:51-08:53Z. Logs and rc: /workspaces/kprog-raw/atetframe142/generate.{log,rc}; outputs gen/. No load/server job started.
Exact next: when generate.rc exists, run /workspaces/kprog-raw/atetframe142/prepare-candidate.py and candidate-frame-evidence.py; collect the reserved first loads with collect.py. Use 16 GiB guest outside generation memory limit. Preserve every same/indexed verdict.
Worktree /var/tmp/kprog-worktrees/kprog-atetframe139 remains at 193b38c1b8 for generation; land/drop using task name atetframe139 before TTL about 11:16Z (reaper acts earlier).
Land only with post-BZEDvA gaining and the new post-TNNfTY accepted; otherwise record verdicts and save/drop. Blocker: candidate generation pending; no external blocker.
