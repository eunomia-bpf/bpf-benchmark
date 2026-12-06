First-read cursor candidate verdicts and native instruction mapping

xtetlimit96 completed the retained-verdict and instruction-mapping step.
Saved production candidates, not landed:
21eee77278 Reapply measured cursor and saved-cell lowering.
c4c3c58ae6 Defer affine cursor reconstruction until its first native read.
c8ed5f5ae4 Require the header to dominate the deferred empty path.
Tetragon 0/14 -> 0/14; representative requests 0/2 -> 0/2. Other applications were not run; their recorded verdicts remain.
The completed xtetlimit95 pipeline compared both representatives with xtetlimit92 using bsame: both different. post-13aOPX had one first load, refused; post-1O5BCt reused that indexed refusal under the same B/context key. This session generated and loaded zero programs.
Both frames are 504 bytes. The first refusal is the processing limit: 16,777,217 instructions at B37458. B37458 stores R6 to frame offset -320 after modulo-2^32 cursor reconstruction, immediately before native P0x21a4 (mov eax,r10d). All 2,706 generated-source BTF line records matched, with zero unmatched records. The instruction location alone does not attribute all cumulative processing work to that instruction.
The generating and launcher source is c8ed5f5ae42a5b35d3a5b63eba54548422904bd7; guest verification source is 42fcceacadeccb063f960d8a1beeaca6b036c403. Detailed file identities are in verify-identity.json.
The xtetlimit95 worktree was saved and removed at 2026-12-06T11:29:59Z, within its TTL. Saved patches: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit95-20261206T112959Z. Only the rebuildable emitted-equivalence executable and empty scratch directories were removed; raw evidence and retained B remain.
Exact next step: in a fresh task worktree restore the three saved candidates; inspect existing diagnostics for this B digest, then take one allowed state-log diagnostic if none exists. Count state signatures at B37452-B37460 and map them to P0x21a4 before selecting the next semantics-preserving lowering change. Preserve native comparisons, modulo-2^32 arithmetic and stack lifetime. Generate/compare only still-refused named requests; first-load only changed reserved B, then land on a named gain.
Blocker to landing: both representatives remain refused at the processing limit. No production changes were made in this session, and none of these candidates was landed. No background jobs remain.
