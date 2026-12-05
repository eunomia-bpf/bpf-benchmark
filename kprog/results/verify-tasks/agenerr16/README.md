# arm64 Tracee helper-result typing

Retained candidate d5a1d62a9f: Tracee named cohort accepted 0/3, refused 3/3. All three refusals occur at B281 after 253 processed instructions. The log tracks R2 as ptr_pt_regs(off=280), while the shared helper declares a scalar argument. The lowering of bpf_task_pt_regs used the scalar-result macro.

Candidate ef7be7eefb6e2914b5ed60a227d5c01c63eab003 changes that call to the existing pointer-result macro. Production delta: +1/-1, plus one freeze row. The read widths and helper invocation remain the same. This follows design step 2, faithful interpreter specialization followed by the stock checker. The task worktree commit hook and git diff --check passed.

Generation is running for post-BYpc61, post-JKA8lH and post-xKDiTz. The pipeline compares retained objects using bsame.py, claims each new B through vindex.py, packages first loads for the two Spark workers and records returned verdicts. The generation subprocess alone has the 6 GB limit; guests run outside that limit. New verdicts are pending; retained cohort counts remain accepted 0/3 and refused 3/3. Application-wide counts remain with the coordinator census.

Raw evidence: /workspaces/kprog-raw/agenerr16/previous-refusals.json. Processes and continuation: snapshot.json and result.md.
