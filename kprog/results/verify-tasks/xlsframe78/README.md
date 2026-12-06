# xlsframe78: numeric spill proof closure

Candidate 52f2606a217cd6ac6aa0aee984bbd76a6c13dc1c: Propagate numeric proofs through machine predecessors, arithmetic and initialized full-width spill reloads; retain full-width discriminator snapshots.
Tracee post-LSEu4v: before 0 accepted / 1 refused; after 0 accepted / 1 refused (named cohort; census owns application totals).
same B; retained refusal; no load.
Frame: {"object": "/workspaces/kprog-raw/xlsframe78/gen/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v/trusted_x86.bpf.o", "frames": {".text": {"bytes": 9, "rounded": 32}, "kprobe/trusted": {"bytes": 528, "rounded": 544}}, "rounded_chain": 576}.
First refusal instruction: None; processed: None.
Value checks: 40960 numeric/arithmetic executions, 8192 CFG-edge executions, 10240 spill-proof executions, 10240 discriminator executions and 3072 mixed-width executions passed; six call-clobber checks passed.
Production landed: False. Raw evidence: /workspaces/kprog-raw/xlsframe78.
Exact next step: Read frames.log and summary.log; inspect the first refusal with its source mapping. If the chain exceeds 512 bytes, measure the remaining full-width scalar components and local proof coverage before further lowering. Otherwise map the first refused instruction to P. Restore the saved 52f2606a21 candidate in the next task worktree; keep the indexed verdict and load only a different B once.
Blocker: candidate has no landed acceptance gain.
No background generation or load remains in this pipeline.
