aframe150: carry native noncoordinate facts into arm64 bit tests

Request: arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY (Tracee).
Candidate production commit: 1324c3530c49a5df87c8daee5a95da7bd8b47198 — Carry native noncoordinate facts into arm64 bit tests.
Verification source commit: c65d03ba6587a59916d4e33853e8757c12664b10.
Disposition: completed; landed=False, saved-and-dropped=True.
Tracee named cohort before: 0 accepted / 1 refused; after: 0 accepted / 1 refused.
Other applications: zero generations and zero loads. Application totals remain with the coordinator census.

The aframe149 diagnostic archive lists cleanly with six regular members. Spark driver 1847889 and guest 1847897 have exited (relay aframe150-1, exit 0); done records uploaded. Local archive server 523001 was stopped after its command line was checked.
The capture contains 751,132 instruction visits across 13,214 distinct instructions. B22253 and B22255 each occur 847 times and map to P0x3778 (load x9 from [x9]); B22299 occurs 770 times at P0x378c (x9 + 128). B12486 and B12487 each occur 829 times with no direct source row; neighboring BTF rows are retained without assigning a source instruction. The earlier B at 0c6acf17db retains its refusal after 16,777,217 processed instructions, stack 440 bytes, stop B8043.

B8043 maps to P0xf08, TBZ x8, #63. P0xf04 sets x8 = (x27 + 32) mod 2^64. x27 originates in P0xcd4's external load or P0xce4's zero path, and can be updated by P0xe7c from x12; the measured loads and moves are listed in instruction-evidence.json. Source analysis proves aliases[8] is False and ghost[8] is False at P0xf08: its numeric bits need no stack or return base. The new lowering carries that fact into the unchanged TBZ/TBNZ handler and preserves both native branch outcomes. Unknown, stack and return-coordinate values keep ordinary materialization. This follows kprog/docs/design.md's faithful-interpreter sentence. The saved copy-tail and tag-word chain is restored in the candidate.

Validation: 50 focused selection cases passed. The actual request rendering uses source facts for 328 bit tests. Generation passed under a generation-only 6 GiB limit. Executable instruction slots: 28,092 before; 26,177 after (1,915 fewer). bsame.py reports different. Index claim exit 1 means reserved; this authorizes one first load of the changed B. The unchanged checker runs outside the generation memory limit.

Actual first-load result: {"key": "arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY", "app": "tracee", "entry": "vfs_writev_magic_return", "rc": 2, "status": "refused"}
Checker summary: /workspaces/kprog-raw/aframe150/result/arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY.log.gz	refused	B18537	BPF program is too large. Processed 16777217 insn	processed=16777217	stack=424

Exact next step: restore candidate 1324c3530c49a5df87c8daee5a95da7bd8b47198 through wt.sh in a fresh task worktree; inspect the newly indexed stop B18537, mapped by retained BTF to P0x33d8 (str x0, [sp, #72], source line 43528). Trace the x0 tag and fixed stack-word stores there and make only the next measured lowering change. A first diagnostic of this new B remains available; the aframe149 capture is the sole diagnostic of the earlier B. Saved candidate: /workspaces/kprog-raw/worktrees-saved/kprog-aframe150-20261206T052711Z. Do not repeat this B load.

Raw evidence: /workspaces/kprog-raw/aframe150/; diagnostic archive: /workspaces/kprog-raw/aframe149/aframe149-diagnostic-result.tar.gz. No timing or paper work.
