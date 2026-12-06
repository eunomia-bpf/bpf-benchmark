# xlsframe76: full-width discriminator snapshots

Candidate 1b4f1de6d78df3ea4219081eaaad07be1372a46a: Retain low-byte branch discriminators in full-width frame spills.
Tracee post-LSEu4v: before 0 accepted / 1 refused; after 0 accepted / 1 refused (named cohort; census owns application totals).
changed B refused; one load; indexed.
Frame: {"object": "/workspaces/kprog-raw/xlsframe76/gen/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v/trusted_x86.bpf.o", "frames": {".text": {"bytes": 9, "rounded": 32}, "kprobe/trusted": {"bytes": 616, "rounded": 640}}, "rounded_chain": 672}.
First refusal instruction: 3; processed: 4.
Value checks: 8192 discriminator/copy/clobber executions and 16000 mixed-width spill executions passed.
Production landed: False. Raw evidence: /workspaces/kprog-raw/xlsframe76.
Exact next step: Read generation and pipeline logs; restore the saved candidate if dropped; map the recorded first refusal to P and its discriminator component, then make the next measured lowering change.
Blocker: candidate has no landed acceptance gain.
No background generation or load remains in this pipeline.
