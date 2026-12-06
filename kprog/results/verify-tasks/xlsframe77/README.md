# xlsframe77: numeric full-width spill lifetimes

Candidate c3e164cb2d9a66fce1dd67336a5d80f068f5b28f: Preserve proven numeric full-width spills in private payload storage while retaining full-width discriminator spills.
Tracee post-LSEu4v: before 0 accepted / 1 refused; after 0 accepted / 1 refused (named cohort; census owns application totals).
changed B refused; one load; indexed.
Frame: {"object": "/workspaces/kprog-raw/xlsframe77/gen/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v/trusted_x86.bpf.o", "frames": {".text": {"bytes": 9, "rounded": 32}, "kprobe/trusted": {"bytes": 528, "rounded": 544}}, "rounded_chain": 576}.
First refusal instruction: 3; processed: 4.
Value checks: 10240 discriminator executions, 16384 full-width scalar executions, and 3072 mixed-width executions passed.
Production landed: False. Raw evidence: /workspaces/kprog-raw/xlsframe77.
Exact next step: Read frames.log and summary.log; inspect the first refusal with its source mapping. If the chain exceeds 512 bytes, measure the remaining full-width scalar components and local proof coverage before further lowering. Otherwise map the first refused instruction to P. Restore the saved c3e164cb2d candidate in the next task worktree; keep the indexed verdict and load only a different B once.
Blocker: candidate has no landed acceptance gain.
No background generation or load remains in this pipeline.
