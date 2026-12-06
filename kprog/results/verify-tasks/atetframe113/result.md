Arm64 Tetragon post-JJoagQ: completed predecessor verdict review.

Candidate 9da16c8dff2b5093a02a4799f3809790f437ac93 (Preserve proven arm64 lookup tags at native arithmetic operands) remains saved and unlanded. origin/master fbbf7f6e832d461fba2ccc7cddb8e76967808276 does not contain it. The predecessor finalizer completed; its log is empty. Worktree removal and saved patch are recorded at /workspaces/kprog-raw/worktrees-saved/kprog-atetframe111-20261206T055320Z/.

The predecessor comparison reports different B. Its single load is durably indexed as refused: B44819, 4,929 processed instructions, stack 392 bytes, invalid func unknown#-1. This session performed one read-only indexed lookup and zero generation, claim or load operations. Source commit: 9da16c8dff2b5093a02a4799f3809790f437ac93. Verification source commit: c65d03ba6587a59916d4e33853e8757c12664b10. Retained index key: 8b131471da0f2b23b0f0c7d377d899c864a39733f1e6d984165417abcf8f8149.

Instruction evidence maps B44819 to the generated return dispatch ARM64_SIM_A64_RET_TO(ARM64_X30, ARM64_SIM_RET_CASES_14bc). Retained native proof disassembly identifies P0x14bc as ret in filter_char_buf_prefix, immediately after P0x14b8 ldr x30, [sp], #0x30. B44819 encodes call immediate -1. The generated C file is absent; the retained object supplies the BTF statement. The existing RET_TO macro checks the restored link-register tag and allowed return cases. These observations locate the refusal; they do not establish which earlier transfer lost the return facts.

Named application counts (accepted before -> accepted after on landed source): Tetragon 0/1 -> 0/1; BCC, Cilium, Katran, OTel, Tracee each 0/0 -> 0/0. Other fourteen frame-group requests retain their existing verdicts. Their requested generation is conditional on this candidate landing, which did not occur. Application census totals are unchanged.

Next step: restore candidate 9da16c8dff and its saved chain through wt.sh in a fresh task worktree. Trace source-proved x30 return-address value/tag facts through P0x14b8 stack restoration into P0x14bc return dispatch, and identify the first transfer that fails to preserve them. Preserve native return semantics and the unmodified checker. For a new compiler candidate, generate only post-JJoagQ, compare with its latest retained B using bsame.py, and claim/load only a different unindexed B once. Other fourteen requests follow a landed gain.

Shared evidence with atetframe112: atetframe113-handoff.md in that task directory and this receipt. Its independent post-BZEDvA refusal at P0x18c stays recorded.

No production change landed in this session. No task worktree was needed for read-only review and receipt creation. No running background jobs or external blockers. Raw records: /workspaces/kprog-raw/atetframe113/. Predecessor raw records and logs: /workspaces/kprog-raw/atetframe111/.
