# xlsframe76: full-width discriminator snapshots

Candidate 1b4f1de6d78df3ea4219081eaaad07be1372a46a: Retain low-byte branch discriminators in full-width frame spills (production candidate, not landed).
Tracee post-LSEu4v: before 0 accepted / 1 refused; candidate verdict pending. Application totals belong to the census.
Restored the eight saved predecessor candidates through 42e7152e92; current change keeps locally recognized masked tag-4 discriminators in full-width private frame components and truncates reloads to exact u32 values.
Validation: 8192 value executions over discriminator/copy/clobber cases and 16000 mixed-width spill executions passed. Retained MIR analysis found seven spill slots and 546 recognized local use sites; this is source evidence, not a generated frame measurement.
Generation PID 731550, started about 08:11:40 UTC, under 6 GiB on CPUs 8-11. Pipeline PID 734225; expected finish about 08:25-08:30 UTC, based on predecessor generation's 739.7 seconds plus one guest load.
Raw generation: /workspaces/kprog-raw/xlsframe76/generate.log; gen/<request>/gen.json and trusted_x86.bpf.o.
Pipeline: /workspaces/kprog-raw/xlsframe76/pipeline.log and pipeline-status.json; frame output frames.log, comparison bsame.log, verdicts/<request>.json and .log.gz, index claim/add/lookup logs, then receipt-commit.log.
The detached pipeline compares the latest retained B, skips an identical B, claims a different B, loads only on reserved (1), records and indexes the verdict, lands on an acceptance gain, and saves/drops on refusal. It updates this result and commits the completed receipt.
Task worktree: /var/tmp/kprog-worktrees/kprog-xlsframe76, created about 08:08 UTC; TTL ends about 11:08 UTC.
Exact next step: read pipeline-status.json and result.md after the pipeline exits. On acceptance check land.log; on refusal map the recorded first instruction to P and the protected component, preserving the measured frame bound for the next candidate. On a pipeline error inspect logs and claims before any load.
Blocker: generation has not produced the candidate B yet; the session ends with the detached pipeline running.
Commits:
1b4f1de6d7 Retain low-byte branch discriminators in full-width frame spills
42e7152e92 Lower initialized scalar spill lifetimes into private payload storage
bde7a1f569 Rematerialize unchanged affine frame values during x86 generation
4eef2f62c2 Reuse disjoint private frame cells after x86 reload recovery
075b39c20d Remove unused reload root bookkeeping
408f585977 Include paired reload analysis in the generation source manifest
ee3dbf1f2f Read scalar-array ownership from the module declarations
93ec12e495 Recover paired private scalar reloads with reaching equality
8fee0b13f4 Restore private discriminator and immutable-frame candidates
