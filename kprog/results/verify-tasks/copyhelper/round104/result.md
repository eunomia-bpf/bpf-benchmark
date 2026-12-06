Copy/fill candidate verdict, round 104

Candidate source and verification source: f0804dedd9dfa320511469a96bd6fb4e9c513f6a. This continues the register-count copy exit-index reconstruction from round 103. Production commits d8e02d8c83, 1138793784 and f0804dedd9 remain saved candidates. This round changes records only.

Pipeline 339988 completed: generation exit 0; both request drivers exit 0. For post-fg2gAp and post-vGBOlO, bsame.py reported different B relative to copyhelper101/candidate2. Both new objects have a 520-byte kprobe/trusted frame and an empty .text frame. The executable/context digest is 2e14095d6dfd3c84d0c57118b104905484b2effc2a18a8f26a95ba358b80b4d8. The first request reserved its index key, received one stock-checker load and recorded refused at 2026-12-06T02:36:32Z. The second request's claim returned retained refused for the matching B/context, so its driver stopped with zero loads. This session made zero claims, zero generations and zero loads. Each earlier B retains its generating commit and verdict.

The B at f0804dedd9 was refused at B364 after 328 processed instructions: an eight-byte write of R3 to fp-520. The measured frame is 520 bytes; the checker summary says stack depth 512. B364 has DWARF line 0. B363 maps to generated C line 325 and P 0x176 (conditional branch); B365 maps to generated C line 329 and P 0x17c (load). The refusal is a compiler spill on that fallthrough edge, rather than a directly mapped P operation. instruction-evidence.json records the adjacent source comments, B digest, all 1,032 fp-520 references, source identities, comparison decisions and the retained cross-request index record. All three frame choices (default, copy-tag storage and tag-word storage) measured 520 bytes. The earlier B at 580f47ee1e remains recorded with its distinct B475872 / P 0x4583 refusal after 239,624 processed instructions.

The named requests gained no acceptance, so copyhelper103 was saved and dropped, with no landing. Saved commits and patches: /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper103-20261206T023940Z/. Worktree removal is recorded in /workspaces/kprog-raw/copyhelper104/worktree-drop.log. Generated source and both machine-IR stages are retained compressed as instruction evidence under /workspaces/kprog-raw/copyhelper104/; 22 scratch record files were preserved there before deleting candidate-generation compiler intermediates. The two retained objects, generation identities and indexed verdicts remain under /workspaces/kprog-raw/copyhelper103/candidate/. The receipt contains the first checker log and request/index records. Round 103's 11 recognition/rendering and 4,087 ordered-copy/exit cases remain recorded with f0804dedd9; this round did not rerun them.

Counts before -> after (retained receipts, no new application census):
- Named x86 Tetragon requests: 0/2 -> 0/2.
- Copy/fill cohort: 33/43 -> 33/43.
- x86 Tracee: 7/8 -> 7/8.
- arm64 Tracee: 26/31 -> 26/31.
- arm64 Tetragon named requests: 0/2 -> 0/2.

Exact next step: in the next bounded task, restore the saved candidate commits through wt.sh, map B364's R3 spill to its selected packed-MIR stack cell and live range using the retained object and compressed machine IR, then shorten or narrow that measured live range while preserving P's state. Generate only these two still-refused requests, compare against their retained f0804dedd9 B with bsame.py, and claim only changed B for first loads. No process from this task remains running. Landing blocker: the candidate still requires a 520-byte frame.
