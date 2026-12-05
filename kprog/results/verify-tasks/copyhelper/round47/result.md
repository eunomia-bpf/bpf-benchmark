# post-7iw23e word-copy processing limit

The named step is complete with instruction/source evidence and one changed-B verdict. post-7iw23e remains refused. No production change was landed.

Restored candidates: 2de613ab7e (freeze rows), e478c620eb (tag packing), 79894250d0 (selected representative stores). New candidate 675e3b94db merges tag stores into one masked update (one production line replaced). Design: faithful interpreter, no sanitization; validation step 2. Its low and packed four-bit tag updates matched 34,816 equivalence cases. Net production diff including the restored candidates: three additions and three deletions; three freeze rows.

A baseline generated at 79894250d0 is bsame identical to retained B at 4be5bc045d, digest a800b5afd787fe664fe890f7b11f28abfcdaa69f2d184ee4c214aa04803e9983; zero baseline loads. Candidate B at 675e3b94db differs, was claimed once, loaded once on Spark1 KVM, and durably recorded with vindex add. Verification tool commit c65d03ba6587a59916d4e33853e8757c12664b10. The stock checker reported 16,777,217 processed instructions, 1,416,332 total states, 1,525 peak states, frame 456, terminal B7182. Prior B at 4be5bc045d keeps its recorded refusal: 16,777,217 processed instructions, 1,440,748 total states, 1,549 peak states. Candidate conditional branches 1,982 -> 1,970; decoded instruction rows 13,835 -> 13,849. P and checker unchanged. Generation processes had 6 GiB limits; guest loads had no such limit.

Counts before -> after: copy/fill cohort 32 -> 32/43; arm64 Tracee 25 -> 25/31; arm64 Tetragon 0 -> 0/2; x86 Tracee 7 -> 7/8; x86 Tetragon 0 -> 0/2. Accepted requests were neither generated nor loaded.

cause.md and btf-instruction-source.json identify the repeated native 64-bit copy loop P0x14c4..0x14dc, its source-load and destination-store distinctions, and the tail joins. The current byte-copy helper does not cover this word-copy pattern. The generic counted-region planner requires a different loop shape.

wt.sh drop saved all four commits at /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper47-20261205T091200Z and removed the task worktree. All generation, transfer and Spark load jobs completed; no task background work remains. Raw logs and B objects: /workspaces/kprog-raw/copyhelper47/. Compiler scratch removed after use.

Exact next step: create a fresh task worktree and address the register-bound stride-eight native word-copy pattern in kprog/verifier_shaping.py, preserving the recovered-read outcomes, stack tags/representatives, exact copied prefix, registers and final flags. Start from cause.md, btf-instruction-source.json, candidate-branch-evidence.json and the saved source.patch. Use the latest retained candidate B at /workspaces/kprog-raw/copyhelper47/gen-candidate/arm64_qemu_corpus_19700101_000002_713901-post-7iw23e/trusted_arm64.bpf.o for bsame; its recorded refusal requires no reload. Land only when the named request gains.

Blocker: the word-copy path still exceeds the stock checker's processing limit. No external execution blocker.
