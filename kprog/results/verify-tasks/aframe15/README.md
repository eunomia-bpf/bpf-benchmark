# aframe15: arm64 frame cohort baseline and load readiness

Checkpoint: 2026-12-03T07:03:06.330002+00:00.
Production changes: zero. New stock-verifier loads: zero.
Verification-tool commit: c6db3ef927932077af2c9cbe7b9507c483d222f9.
Verification-tool tree: 4bab618b8750593eaf1f2ca06a03853834558849.

## Retained named counts

| Application | Accepted before | Accepted at checkpoint |
| --- | ---: | ---: |
| Tetragon | 0/33 | 0/33 |
| Tracee | 1/16 | 1/16 |

The previously accepted Tracee request is post-NseALb from db3677492b.
The remaining generation cohort has 48 requests: Tetragon 33 and Tracee 15.
summary.tsv records the retained first refusal and generation status for each
request; not-loaded is the new-verdict field until the newly generated B is loaded.
The coordinator census supplies application-wide counts.

## Instruction evidence

All 48 retained verifier logs were first summarized with vlog.py. The refusals
are 33 Tetragon stack writes, 10 Tracee stack writes, three Tracee pointer
additions and two Tracee range accesses. Baseline summaries and request records
are in /workspaces/kprog-raw/aframe14/baseline-vlog.txt and baseline-summary.json.

post-3JT6pR: refused B0, invalid write to stack R10 off=-592 size=8,
processed 1. R1 is ctx and R10 is fp0 when B0 spills R1 to fp-592.
post-nTe0IC: refused B15202, invalid write to stack R10 off=-728 size=8,
processed 20955. B15200 loads a scalar from fp-488, B15201 subtracts 2,
and B15202 spills it to fp-728. The register and branch context is in
/workspaces/kprog-raw/aframe13/baseline-context.txt. These are generated-B
frame accesses; P-side classification remains open.

## Active generation and transfer

The inherited generation continues without a second copy. The pilot worker
runs post-3JT6pR followed by post-nTe0IC. Five workers run remaining-46.tsv;
their current requests are post-7Jk1zZ, post-JJoagQ, post-7d0EC6,
post-BZEDvA and post-HE6rjy. At this checkpoint all six are in LLVM object
generation and no gen.json exists for them. Their ordered MIR files are
115986839 to 121824389 bytes; object output is still zero bytes.
/workspaces/kprog-raw/aframe14/process-aframe15.txt records the active processes.
The two worktrees have no tracked production edits.

| Worktree | Generation source | Three-hour deadline UTC |
| --- | --- | --- |
| aframe13 | e0c678616dc8a1dcefbd5347e945d01896bc792e | 2026-12-03T09:15:44.991995+00:00 |
| aframe14 | 13f85224a129f6fa98674ac106ba3cf37ad5d07b | 2026-12-03T09:38:32.042240+00:00 |

The existing Spark driver PID 1004838 waits for input on spark1, under
/home/yunwei37/kprog-verify/aframe14. Its task guest starts when the first
batch reaches queue/. No guest or retained B load was started by this session.
The prepared pack-ready.py and spark-driver.py are reused. The laptop transfer
helper is cx/aframe14/transfer.ps1; it was exercised from cx/aframe15 and found
no new B. Windows OpenSSH is the Spark transport.

## Exact next step

Continue the existing generation in both worktrees. Poll generation.log,
generation.rc and gen/*/gen.json under /workspaces/kprog-raw/aframe13 and /workspaces/kprog-raw/aframe14.
Run the existing laptop transfer.ps1 from the cx/aframe15 directory so its
transfer markers are reused. It calls pack-ready.py, transfers each new input
batch to the waiting driver, retrieves each result archive into /workspaces/kprog-raw/aframe14,
extracts verdicts and starts with vlog.py. Each newly generated B is loaded once.
Read the register and branch context around each new refusal. Start frame
correction only from the resulting B instruction evidence; the source files
are kprog/arm64/arm64_sim_local_bpf.h,
kprog/arm64/micro-prog/arm64_abi.py and
kprog/arm64/micro-prog/generate_micro_sim_proofs.py.

The immediate dependency is completion of the active LLVM compilations.
The batch of stock-verifier loads remains pending. Active worktrees are
preserved for those jobs. Timing and frozen P are unchanged.
