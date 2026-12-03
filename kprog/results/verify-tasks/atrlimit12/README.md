# Arm64 Tracee copy-loop and alias-invalidation diagnosis

Generation source: `e32478ccfc636407a288294ed0fb049185f32852`.
Verification-tool generation commit: `7af777daa2130dff6b77289e410a0e3e1cdbb473`.
Guest driver source: `8991e944c9c63730bac0b60e84d43ad8ffc7a415`.
Loader source: `270188eed92fbcc3152e253a90ba61b86371f2b1`.
Raw records: `/workspaces/kprog-raw/atrlimit12/`; generated objects remain in
`/workspaces/kprog-raw/atrlimit11/gen/`. Production changes: zero.

| Application | Scope | Before accepted | After accepted | New loads |
|---|---|---:|---:|---:|
| Tracee | post-JKA8lH | 0/1 | 0/1 | 1 |
| Tracee | post-BYpc61 and post-JKA8lH | 0/2 | 0/2 | 1 |
| Tracee | retained five-request group | 1/5 | 1/5 | 1 |

Application-wide counts belong to the coordinator census; no census ran here.
Other applications were outside this task.

The predecessor generation driver completed with status 0. `post-JKA8lH`
generated in 488.7 seconds and its new B loaded once on Spark1 in a task-owned
2 GiB KVM guest, using the retained loader and guest driver. The stock checker
refused at B231935: `BPF program is too large. Processed 16777217 insn`.
The summary records stack 448, max_states_per_insn 7, total_states 1192518,
peak_states 12780. The guest completed and powered off. The predecessor's
`post-BYpc61` verdict stays retained and was not loaded again.

## Instruction evidence

The retained post-BYpc61 verifier-log suffix contains 125244 instruction
records, spanning 1196 unique B indices. Of these, 124228 records fall in
B231026--B231405. B231026 has 695 logged visits and the static backedge
B231405 -> B231026 has 694. These are counts of the preserved log suffix;
`verify_b.cpp:34-36` copies the tail of the large checker log into the caller's
buffer. The processed total above comes from the checker's own final summary.
`post-BYpc61-visits.tsv.gz` and `post-BYpc61-branches.tsv.gz` retain all suffix
instruction and branch counts. Static backward-branch interval counts are in
`post-BYpc61-loop-counts.json`; overlapping intervals are not additive.

Debug-line mappings associate B231083 with generated C line 16947, native
0x502c (`strb w16, [x8, x11]`). The surrounding P loop at 0x5018--0x5034
compares the index, loads a byte, tests it, stores it, increments and branches.
At the first logged B231026 visit the length bound is 2--4095 and the current
index is zero. The refusing B231935 maps to generated C line 17067, native
0x50cc (`strb w9, [x23, x8]`), after the copy loop. The refusing branch tests
a saved-stack tag byte against 11; its R2 is zero and R1 is 0x0b000000000000.
The new post-JKA8lH log ends at the same B instruction with the same counters.

`ARM64_SIM_L_STORE_ADDR` calls `ARM64_SIM_L_SCALAR_STACK_ALIAS_WRITE` after
an ordinary store. Without `ARM64_SIM_STACK_NO_OPAQUE_ALIASES`, this expands
into an unrolled scan of saved stack tags, testing tag 11 and clearing it.
The generated source lacks that define. Its helper set has exactly one entry
outside the generator's `nonalias_calls` set: `bpf_task_pt_regs`.
The existing wrapper uses `ARM64_SIM_L_HELPER_SCALAR_RESULT`. The kernel helper
at `kernel/trace/bpf_trace.c:778-792` returns `task_pt_regs(task)` and declares
a `pt_regs` BTF pointer result. Source and instruction excerpts are retained.

This identifies a B-side simplification candidate: preserve the helper's
nonalias provenance so that ordinary map-buffer byte stores do not expand
into repeated private-stack-tag scans. Acceptance of that change remains
unmeasured. P-side classification remains open; no P-side refusal is claimed.

## Next step

Create the next task worktree with `coordinator/wt.sh new <task>`.
Start with `kprog/arm64/micro-prog/generate_micro_sim_proofs.py:1198-1220`,
`kprog/arm64/arm64_sim_local_bpf.h:1190-1207,2436-2453,2836-2837`,
and this receipt's `alias-source-evidence.txt` and `post-BYpc61-alias-analysis.json`.
Establish the nonalias contract of `bpf_task_pt_regs` from its existing kernel
implementation and modeled wrapper, then implement the corresponding B-side
provenance change. Generate fresh B for post-BYpc61 and post-JKA8lH, load each
once, and land on gain with no accepted named program lost. The coordinator
census supplies the five-program and application totals.

The clean predecessor worktree was dropped after generation completed:
`worktrees-saved/kprog-atrlimit11-20261203T055453Z`. No generation or load job
remains from this task. The exact blocker is the two recorded exploration-limit
refusals; the B-side candidate awaits implementation and a new load.
