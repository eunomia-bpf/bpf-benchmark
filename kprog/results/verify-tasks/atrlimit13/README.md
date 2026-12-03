# Arm64 Tracee helper provenance candidate and generation memory boundary

Generation base: `1edfc34dc44cc98f8c9252303cda2e09ee899a74`; candidate: `candidate.patch` (two added lines).
Verification generator source: `7af777daa2130dff6b77289e410a0e3e1cdbb473`.
Guest driver source: `8991e944c9c63730bac0b60e84d43ad8ffc7a415`; loader source: `270188eed92fbcc3152e253a90ba61b86371f2b1`.
Raw records: `/workspaces/kprog-raw/atrlimit13/`.
Production changes landed: zero. Newly generated loadable B: zero. New loads: zero.

| Application | Scope | Before accepted | After retained accepted |
|---|---|---:|---:|
| Tracee | post-BYpc61 and post-JKA8lH | 0/2 | 0/2 |
| Tracee | five-request exploration-limit group | 1/5 | 1/5 |

No application census ran; other applications were untested. These counts retain
prior verdicts. The two retained logs each refuse at B231935 with 16777217
processed instructions and stack depth 448, as summarized with vlog.py.

## Candidate and evidence

`bpf_task_pt_regs` returns `task_pt_regs(task)` and has a pt_regs BTF pointer
result. On arm64, `task_pt_regs(p)` is `(struct pt_regs *)(THREAD_SIZE +
task_stack_page(p)) - 1`: storage on the task kernel stack, outside the private
simulator stack arena. Both P entries call bpf_get_current_task_btf immediately
before bpf_task_pt_regs. The candidate adds this helper to the existing
nonalias_calls set. Its generated source emits ARM64_SIM_STACK_NO_OPAQUE_ALIASES.
Destination-aware stack tag handling remains in the existing implementation.
This follows design.md: “用 eBPF C 写一个目标 ISA 的忠实解释器。针对某个具体目标程序特化”.
The candidate has no measured checker result; P-side classification remains open.

## Generation outcome and next step

Under RLIMIT_AS=4 GiB, post-BYpc61 failed in 169.4 s and post-JKA8lH in 161.3 s;
both report LLVM ERROR: out of memory and frontend exit code 134. A fresh
post-BYpc61 generation used RLIMIT_AS=16 GiB with a 4 GiB aggregate RSS guard.
The guard measured 4592578560 bytes and stopped the task process group with
SIGTERM (driver rc -15). The 4 GiB threshold was crossed between samples.
No guest was started. All task generation processes ended.

The worktree was dropped; its patch was saved under
`/workspaces/kprog-raw/worktrees-saved/kprog-atrlimit13-20261203T061125Z/`.
The retry compiler intermediates under `/var/tmp/kprog-tmp/atrlimit13-retry`
were removed after preserving the records.

Next: arrange generation resources beyond the observed 4592578560-byte RSS,
within the coordinator resource allocation. Create a fresh task worktree, apply
`candidate.patch` to `kprog/arm64/micro-prog/generate_micro_sim_proofs.py`, and
use `requests.tsv` to generate fresh B for both requests. Existing package.py
and load.py in the raw directory provide the Spark1 transfer/load pattern;
adapt their task paths to the new task. Load each new B once and summarize
with coordinator/tools/vlog.py. Check affected accepted post-1Pr8DN before
landing on gain with no accepted program lost; the census supplies wider counts.
The blocker is the generation memory budget; acceptance remains unmeasured.
