# aframe13: arm64 frame cohort generation checkpoint

Checkpoint: 2026-12-03T06:33:32.869860+00:00.
Generation source: e0c678616dc8a1dcefbd5347e945d01896bc792e.
Verification-tool commit: c6db3ef927932077af2c9cbe7b9507c483d222f9.
Verification-tool tree: 4bab618b8750593eaf1f2ca06a03853834558849.
Production changes: zero. New stock-verifier loads: zero.

## Counts

| Retained named application set | Before accepted | At checkpoint |
| --- | ---: | ---: |
| Tetragon | 0/33 | 0/33 |
| Tracee | 1/16 | 1/16 |

The accepted Tracee request remains post-NseALb from db3677492b.
The retained cohort has 48 remaining requests, stored in remaining-48.tsv.
The prompt also names six requests outside that cohort: post-FAehEo,
post-T5EMM4, post-B0KoCB, post-B8AtyB, post-BaOvv0 and post-FALQqL.
Their request rows are stored separately in prompt-extra-6.tsv.
Application-wide counts come from the coordinator census.

## Baseline and active generation

Each of the 44 original frame logs was summarized with vlog.py before reading
context. The two selected requests have these retained first refusals:

| Request | Verdict | B index | Checker refusal | Processed |
| --- | --- | ---: | --- | ---: |
| post-3JT6pR | refused | 0 | invalid write to stack R10 off=-592 size=8 | 1 |
| post-nTe0IC | refused | 15202 | invalid write to stack R10 off=-728 size=8 | 20955 |

The baseline context is saved in baseline-context.txt. The first request writes
the incoming ctx at B0 to fp-592. The second returns from a read helper, loads
a scalar from fp-488 at B15200, subtracts 2 at B15201, then writes it to fp-728
at B15202. These are generated B frame accesses. No P-side classification has
been established for either request.

One generation worker runs the two pilot-2.tsv requests sequentially from the
unchanged task worktree. At this checkpoint post-3JT6pR is in LLVM compilation;
post-nTe0IC follows it. Generated C has 14580 lines and 1398004 bytes. The active
compiler has continued consuming one CPU core. process-checkpoint.txt records
the exact process state; summary.json records the checkpoint and input digests.

## Continuation

Continue the existing generation; do not start a second copy. The worktree is
/var/tmp/kprog-worktrees/kprog-aframe13. Raw files are in
/workspaces/kprog-raw/aframe13. generation.pid names the launcher;
generation.log and generation.rc record progress and completion. The worktree
must remain present while that process uses it; wt.sh enforces its three-hour TTL.

After generation.rc appears, inspect the two gen.json records. Run pack.py in
the raw directory, transfer pilot-2-input.tar.gz and spark-load.py through the
laptop with Windows OpenSSH to /home/yunwei37/kprog-verify/aframe13 on spark1,
and run spark-load.py there. This creates only the task's independent two-vCPU,
2 GiB KVM verification guest and exits it after one load per new B. Retrieve
result.tar.gz to pilot-2-result.tar.gz and extract into pilot-2-verdicts. Start
with vlog.py on its logs, then read only refusal context. inspect-b.py records
per-section direct frame offsets. All load artifacts and logs belong on the PVC.

Then record each new verdict, diagnose the first refusal and continue the
remaining requests. For auxiliary lifetime work start at
kprog/arm64/arm64_sim_local_bpf.h:ARM64_SIM_L_SCALAR_STACK_INVALIDATE,
kprog/arm64/micro-prog/arm64_abi.py:color_stack_words and
kprog/arm64/micro-prog/generate_micro_sim_proofs.py:render_program.

The next dependency is completion of the active compilation and the first
new load. No guest, timing run or production source edit was started.
