Candidate commit: 3c17c36b197203ab2901e8c2cf3b1bc2caaa93e7 Preserve cached scalar ranges across partial x86 stores (saved; not landed).
Production landed: none. Tetragon named shared-B group accepted 0/14 -> 0/14; refused 14/14 -> 14/14.
B at 21fa46ce4a remains refused: 16,777,217 processed, B38037/P0x2361.
B at 3c17c36b19 is refused: 16,777,217 processed, B30518/P0x1f31; stack frame 504 B, rounded 512 B.
One prior generation; bsame different; one prior indexed load; verdict durably recorded by xtetlimit59. This task generated and loaded zero programs.
Verification guest source: e23312a465d151ebdc0558343476c13021930a47; launcher source: 3c17c36b197203ab2901e8c2cf3b1bc2caaa93e7.
Mapping: DWARF inlined call site at generated C line 15632, BTF source text at B30519, preceding P0x1f31 marker (32-bit scalar load).
The measured refusal is the checker processing limit. The instruction where it ends does not by itself identify the dominant state-growth site.
Saved worktree: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit59-20261206T032558Z; worktree removed. Completed compiler intermediates removed from /var/tmp/kprog-tmp/xtetlimit59.
Pipeline PID 401055 finished at 2026-12-06T03:20:22Z; no background jobs remain for this task.
Exact next step: Restore saved candidate 3c17c36b197203ab2901e8c2cf3b1bc2caaa93e7 through wt.sh in the next task; measure interval and metadata joins around B30516-B30519/P0x1f31 with one diagnostic state capture for this B, then base the next semantics-preserving lowering change on those measured joins. Keep its indexed refusal and do not repeat its verdict load.
Blocker to landing: no named acceptance gain; processing limit at B30518.
