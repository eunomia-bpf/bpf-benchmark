xtetlimit77: narrow scalar comparison lowering and measured state classes

The e99ec2efc7 diagnostic completed with exit 0 and analysis exit 0. It captured 846184 instruction annotations over 1302 distinct instructions. The indexed refusal remains with that B: processed 16777217, first stop B37639, frame 504 bytes. This session performed no diagnostic load.

Joining the histogram to all-source-mappings.json maps B37639 to the zero flag consumed by SETNE DIL at P0x2254, defined by CMP R13D,5 at P0x2250. At B37637, R4 and fp-336 each have 1052 constant-6 annotations and 530 full unsigned-32-bit annotations. B37639 has 1051 constant-6 and 530 full unsigned-32-bit annotations; its remaining captured annotation has no R3 field. B37642 applies 64-bit negation and B37644 shifts the negate/OR result by 63. These are recorded instruction annotations, not complete checker-state snapshots.

The busiest span starts B39022, with 2979 visits, mapped to the folded Boolean write at P0x2351. R6 and R9 each have [0,1] in 1838 annotations, [2,3] in 929, and constant 2 in 212. At B39033, mapped to P0x2363, the reload of fp-336 has 1840 constant-6 and 915 full unsigned-32-bit annotations; 224 visits have no such field. The capture records scalar-class variation at this spill; it does not establish a cache-tag split or identify the earlier defining store of R13.

Candidate commits in the task worktree:
496285097b restores eaa80d45be on current master.
7a78381bc4 restores e99ec2efc7 on that source.
3f9e5f2f82 materializes zero flags for source widths up to 32 bits with zero-extension, unsigned 64-bit subtraction of one, and shift by 63. For v in [0,2^32-1], (v-1) modulo 2^64 has bit 63 set exactly when v=0. Full-width flag materialization keeps its previous expression. This follows design.md, 按程序特化 step 2, simulator 在编译期针对这份数据做特化. No source P, kernel, checker, timing path or benchmark setting changed.

Validation: Python syntax check passed. The actual compiled standalone helper was interpreted for 165540 inputs: every 16-bit input, 32-bit boundaries, 100000 deterministic 32-bit samples, and arbitrary upper ABI register bits. Its result equals the source zero flag for all cases. The helper source is /workspaces/kprog-raw/xtetlimit77/zero32.c; compile with clang-18 -target bpf -O2 before running check_zero32.py. The generated helper has 7 instructions including ABI normalization and return.

The asynchronous driver /workspaces/kprog-raw/xtetlimit77/run.sh generates only post-13aOPX and post-1O5BCt from this worktree, one worker on CPUs 8-19 with a 6 GB generation limit. Guest loads run outside that limit. Its load_once.py compares each object to its retained xtetlimit75 object, stops at bsame same, stops at retained or busy index claims, and records a first load only after reserved. Verification identities are written before loading. Driver PID and current statuses are recorded in result.md. No new verdict or acceptance count is asserted before outputs exist.

Retained landed application counts: x86 Tetragon accepted 0/14 -> 0/14; refused 14/14 -> 14/14. Other applications are outside this task. The other twelve requests have not been generated or loaded. The candidate remains unlanded while the pipeline runs. The task worktree is /var/tmp/kprog-worktrees/kprog-xtetlimit77, created around 2026-12-06T07:17Z, TTL at most 3 hours.

Next step: consume generation.exit, load-driver.exit, comparison records, claim records and load-results-all.json; inspect each new object's frame (at most 512 bytes) and summarize any first-load logs with vlog.py. Land with wt.sh land xtetlimit77 if the named requests gain, then cover the other twelve requests without retained acceptances. If no request gains, preserve each verdict with its B and generating commit, save/drop this worktree, and choose the next lowering step from the new first refusal and the mapped state evidence. Preserve all raw data. The current blocker to landing is the pending representative verdicts.
