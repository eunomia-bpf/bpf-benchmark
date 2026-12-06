Affine cursor reconstruction at the first native read

xtetlimit95: candidate implemented; representative generation/load pipeline active.
Production candidates (saved in the object store, not landed):
21eee77278 Reapply measured cursor and saved-cell lowering (eight production/proof files plus freeze evidence, +1698/-52).
c4c3c58ae6 Defer affine cursor reconstruction until its first native read (two production files, +17/-1).
c8ed5f5ae4 Require the header to dominate the deferred empty path (one production line).
Tetragon 0/14 -> retained 0/14; representatives 0/2 -> retained 0/2. Other applications unchanged, not run.
Cursor representation keeps the entry base at P0x21a0, reconstructs modulo-2^32 at first native read P0x21a4 and final exit P0x2393, and retains the existing bounded cumulative advance <=400 and all native comparisons/scratch writes.
Checks passed: 16,640 traces, 106,938 advances, 19,564 empty steps, 6,710 early exits; 12 structural/tag premise mutations declined; emitted C arithmetic snippets passed 33,800 boundary/advance cases with register-write stubs. Whole-program frame and acceptance checks are pending.
One initial generation at c4c3c58ae6 was stopped before a completed B or any load while the empty-edge premise was added; its logs remain under /workspaces/kprog-raw/xtetlimit95/initial-attempt.
Active PID 117372, started 2026-12-06T11:18:42Z; expected completion around 2026-12-06T11:24Z. Outputs: /workspaces/kprog-raw/xtetlimit95/{generation.exit,load-driver.exit,load-results-all.json,frames.json,end.utc}. The driver uses bsame against xtetlimit92, stops at same/retained/busy, and first-loads only changed reserved B outside the generation memory limit.
Worktree /var/tmp/kprog-worktrees/kprog-xtetlimit95; created 2026-12-06T11:05:32.066557+00:00, TTL deadline 2026-12-06T14:05:32.066557+00:00. Keep it until the pipeline finishes, then land on a named gain or save/drop it.
Exact next step: read those existing completion/results files without restarting the pipeline. Finish only an interrupted generation/load, keeping every retained/indexed verdict. Inspect frame <=512 B and the first refusal index/processed count. On a gain, wt.sh land xtetlimit95 and cover the other twelve still-refused requests; otherwise map the new first refusal with the retained BTF/native source and save/drop with the measured cause committed. Remove only rebuildable scratch after its use ends.
Blocker to landing: representative verdicts pending; no new named acceptance yet. No timing, paper, kernel or checker changes.

The candidate follows kprog/docs/design.md: 用 eBPF C 写一个目标 ISA 的忠实解释器. The structural matcher requires exact empty-path, first-read, dominance and exit predecessors, and a scalar entry R10. The generated header representation is private simulator state; full native values are restored before observation. Existing verdicts at e58890358f remain with their B. The test archive contains the model, emitted snippets, host snippet test and generation/load drivers. Raw measurements and logs stay under /workspaces/kprog-raw/xtetlimit95.
