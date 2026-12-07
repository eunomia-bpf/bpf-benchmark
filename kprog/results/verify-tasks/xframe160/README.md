xframe160 result

Commits in the task worktree:
6d9525e5fd Recover saved-cell lowering for spill lifetime mapping.
30582e4bc4 Retire dead private spills at native POP handlers.
Neither commit is landed. The candidate follows design step 2: specialize
the faithful simulator into straight-line instruction handlers.

Recovered B at 6d9525e5fd is executable-equivalent to retained B at
62a26f3d4a by bsame.py. The retained refusal remains: 16,777,217 processed,
terminal B328589, 472-byte frame, rounded chain 480 bytes. Verification
source remains 42fcceacadeccb063f960d8a1beeaca6b036c403.
No new claims or checker loads occurred.

Final machine IR maps fp-344 -> spill 255, fp-352 -> spill 256,
fp-384 -> spill 260. These are compiler-private spill slots, with no
address computations or unrecognized references. They have changing
compiler lifetimes rather than one permanent simulator-field binding.
A byte-level traversal from both POP entries (source lines 5809/5811)
finds zero incoming-byte reads before overwrite for all three slots.
For fp-384 the traversal follows partial writes and 139,325/139,321
CFG states; for fp-344 1,838/1,834; for fp-352 24/20.
The first two layouts require 584 bytes; the selected packed-tag layout
reproduced the retained B and its 472-byte frame.

The candidate computes backward byte liveness over the machine CFG and
writes zero only into dead, non-addressed private spill cells at native
POP handlers. Live spills and restored native register values retain
their semantics. The Boolean return remains live. Four focused tests
pass: live Boolean, partial write with later upper-byte read, addressed
storage, and overwrites on every successor. Both saved-cell tests pass.

Before: 4,673 reconstructed incoming annotations at each of B328545 and
B328580; 2,346 distinct alpha states. After: pending candidate generation
and its first stock-checker verdict; no after count is claimed.

Counts before -> after (supplied snapshot; no new census):
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.

The only remaining dependency is generation PID 836220 (running), expected
by 2026-12-07T01:24:00Z. Log: /workspaces/kprog-raw/xframe160/generation.log.
Exit file: /workspaces/kprog-raw/xframe160/generation.exit.
The task worktree stays at /var/tmp/kprog-worktrees/kprog-xframe160; created around
00:59Z, TTL at most 3 hours. No other task job is running.

Exact next step: read generation.exit and the generated gen.json.
If exit 0, run bash /workspaces/kprog-raw/xframe160/load.sh outside any memory
limit, through setsid nohup with stdout/stderr on the PVC and stdin
/dev/null. Its driver compares against xframe157 with bsame.py, stops on
same, and otherwise claims once; retained/busy claims stop before load.
A reserved changed B receives one run_guest.sh load and a durable index
add, then vlog.py summary. All paths and scripts are prepared.
If the changed B is refused at the processing limit, use the permitted
single diagnostic capture for that B to count POP states and record its
instruction evidence; do not reload an accepted retained B. On a named
gain, land with wt.sh land xframe160. Otherwise save/drop the candidate
with wt.sh drop xframe160 and commit the completed verdict receipt.
If needed, regenerate and compare only remaining named requests without
retained acceptances. Remove compiler intermediates when their mapping
and verification step finishes. Keep every raw log and result.
