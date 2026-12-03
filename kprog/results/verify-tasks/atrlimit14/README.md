# Arm64 Tracee helper-provenance candidate load results

Generation base: `e0c678616dc8a1dcefbd5347e945d01896bc792e` with the two-line
`candidate.patch` applied to the arm64 generator. Production changes landed: zero.
Generation driver: `c6db3ef927932077af2c9cbe7b9507c483d222f9`.
Guest driver: `8991e944c9c63730bac0b60e84d43ad8ffc7a415`.
Loader source: `270188eed92fbcc3152e253a90ba61b86371f2b1`.
Raw records: `/workspaces/kprog-raw/atrlimit14/`.

| Application | Scope | Before accepted | After accepted |
|---|---|---:|---:|
| Tracee | two newly generated and loaded requests | 0/2 | 0/2 |
| Tracee | five-request exploration-limit group, three verdicts retained | 1/5 | 1/5 |

| Request | Prior refusal B index | New refusal B index | Processed instructions | Stack bytes |
|---|---:|---:|---:|---:|
| post-BYpc61 | 231935 | 120363 | 16777217 | 440 |
| post-JKA8lH | 231935 | 120363 | 16777217 | 440 |

Both new logs report `BPF program is too large. Processed 16777217 insn`.
Each new object was loaded exactly once on spark-9773. The prior two logs each
report 16777217 processed instructions and stack depth 448. Other applications
were untested; no application census ran. post-1Pr8DN retains its prior accepted
verdict and was not regenerated or loaded in this step.

## Candidate and execution

The candidate adds bpf_task_pt_regs to nonalias_calls. The kernel helper returns
task_pt_regs(task), storage on the task kernel stack outside the private
simulator arena; the retained helper contract and native call-site excerpts
record its provenance. Generated C emits ARM64_SIM_STACK_NO_OPAQUE_ALIASES.
Generation used RLIMIT_AS=16777216 KiB, one request at a time on CPUs 8-19.
post-BYpc61 generated in 465.7 seconds; post-JKA8lH in 439.5 seconds.
The generation driver completed with two generated objects and zero errors.

## Refusal evidence and next step

The short new register/branch excerpt reaches B120363 after a zero byte store,
with R7=1043, a bufs map pointer, and a path-buffer offset in 12236..16329.
B120350 branches on the copied length; B120352..120360 compute the offset,
write '/' and subtract the copied length. Debug line information places this
region at generated C lines 17054, 17063, 17066 and 17069, corresponding to
P's path update at 0x50b0..0x50d0. P's inner copy loop is 0x5018..0x5034.
Both logs report max_states_per_insn=17, total_states=830962, peak_states=3096.
The P-side versus translation-state cause remains open.

The candidate gained no acceptance and was saved without landing. The task
worktree was dropped after generation and both guest loads completed. Raw B
and proof objects remain in gen/ and the compressed full logs are retained.
No task generation process or guest remains.

Next: create a fresh task worktree and start from candidate.patch,
post-BYpc61-refusal.txt, post-BYpc61-b-instructions.txt and
post-BYpc61-p-loop.txt. Map the stack-tag dispatch adjacent to generated C
line 16973 and the outer P backedge at 0x50d0 -> 0x4c48; determine which
remaining state distinctions are translation bookkeeping and which are P's
bounded copy/path behavior. The retained new B is
/workspaces/kprog-raw/atrlimit14/gen/arm64_qemu_corpus_19700101_000002_713901-post-BYpc61/trusted_arm64.bpf.o.
The same short refusal for post-JKA8lH is in post-JKA8lH-refusal.txt.
Generate changed B for any next candidate and load it once. Check the affected
accepted control post-1Pr8DN before landing any gain; the census supplies the
other application counts. The blocker to landing this candidate is the two
remaining exploration-limit refusals.
