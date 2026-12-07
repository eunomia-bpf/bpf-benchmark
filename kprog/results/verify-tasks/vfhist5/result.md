vfhist5 complete: candidate frame and indexed refusal recorded with instruction evidence.
Candidate 022f0a75bc192d8a2bd17e7c59f038e627b00b14 — Shorten private x86 pointer-cell lifetimes for oversized frames (24 additions, 7 deletions, 4 files); saved, unlanded.
Named post-x5cCW4 0/1 -> 0/1. Historical Tracee 75/95 -> 75/95; Tetragon 18/38 -> 18/38; OTel 6/6 -> 6/6; total 99/139 -> 99/139.
Frames main/helper: 584/16, 576/16, 576/16, 752/16 B. Final layout has 30 excess spill objects 553-582, offsets -520 through -752.
One changed B, one reserved claim, one stock-checker load, one indexed refusal. Verify-tool/generation commit 022f0a75bc. First refusal B116879, R9 store at R10-520, processed=7456; native branch 0xfdd -> 0x1056, generated line 3727.
The initially missing inner-shape context was corrected with retained vfhist3 shapes before any load. Refusal log /workspaces/kprog-raw/vfhist4/loads-1/x86_kvm_corpus_20261201_143829_608812-post-x5cCW4.log.gz.
Candidate worktree saved/dropped at /workspaces/kprog-raw/worktrees-saved/kprog-vfhist4-20261207T013531Z/. Unused vfhist5 worktree dropped. No production landing; no running jobs; no pending claims.
Exact next step: new task worktree at master; use the existing smallest 576-byte layout, inspect baseline excess MIR objects 554-562 against native stack reads/writes, implement proven pointer/metadata live-range or spill-storage reduction, generate only post-x5cCW4, bsame against candidate and baseline, and load only a different unindexed B once. Blocker: main frame exceeds 512 bytes.
Receipt kprog/results/verify-tasks/vfhist5/README.md.
