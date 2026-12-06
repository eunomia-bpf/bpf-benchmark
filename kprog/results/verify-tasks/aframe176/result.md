aframe176: scalar replacement completes under 6 GiB; promotion measurement pending.
Production commits: none (zero production lines). Receipt: see README.md and phase-measurements.json.
SROA skip-mem2reg: exit 0; peak 2,611,380 KiB; elapsed 29.87 seconds; sliced.bc 91,307,516 bytes.
Promotion/O2: PID 82826, last pass PromotePass on the 6,280,600-instruction entry; final peak/exit pending.
Instruction evidence: 707,588 allocations and 42,144 PHIs across sliced.bc; 512,097 allocations are i64.
Counts before -> after: bcc 23/23 -> 23/23; cilium 27/28 -> 27/28; katran 1/1 -> 1/1; otel 6/13 -> 6/13; tetragon 66/115 -> 66/115; tracee 137/169 -> 137/169. All 260/349 -> 260/349; indexed coverage 260/326 -> 260/326. Fixed aframe171 snapshot.
Named requests: 20; no B generation, comparison, load, claim or new verdict. No indexed records for these request ids in the snapshot.
Task worktree unchanged, saved and dropped 2026-12-06T10:51:49Z. Running job has no worktree dependency.
Background: worker 82168, time 82825, opt 82826; expected promotion.log, promotion.time, phases.tsv, done.rc under /workspaces/kprog-raw/aframe176/ and successful /var/tmp/kprog-tmp/aframe176/frontend.bc. Start approximately 10:49Z; completion time unmeasured. Analysis PID 83698 finished.
Exact next step: when phases.tsv contains promotion, run python3 /workspaces/kprog-raw/aframe176/summarize.py and record final peak, exit and pass. On completion under the bound, implement measured split plus bounded frontend in a fresh worktree, preserving BTF metadata; compare two prescribed retained refused requests, generate only the named 20, claim/load changed B once and land a gain. On allocation failure, change handler/state expansion for the measured PromotePass input. No waiting session remains.
Blockers: final promotion/O2 measurement pending; production implementation and 20 generation verdicts remain unresolved.
