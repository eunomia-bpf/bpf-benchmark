# arm64 Tracee frame measurement

Named request: arm64_qemu_corpus_19700101_000002_713901-post-HZ4h1r.

The existing aframe261 generation at source and verification commit 330214eed800fc33350211262b3270c49ada8e52 completed with final.rc 1. Frontend IR emission and O2 optimization completed. Object emission stopped in llc-18 prologepilog because the frame exceeds its configured 4096-byte compilation limit. This session read the existing result and made no production change.

Stage-profile.json records peak RSS KiB: frontend 5276788, O2 4688408, packet-bounds 121616, clang 157048, llc 136540. The frontend module has 6210289 instructions; the optimized frontend has 203087; bounds IR has 67389. This run reached object emission within the generation memory limit.

A MIR-only prologepilog diagnostic, with a 65536-byte compiler diagnostic limit, measured a single 5696-byte frame, also 5696 bytes after 32-byte rounding. The diagnostic produces MIR, with no bytecode object or checker load. The stock checker frame limit remains 512 bytes. The original 4096-byte diagnostic run also exits 1. Logs remain at /workspaces/kprog-raw/aframe261/frame-build.log and /workspaces/kprog-raw/aframe264/frame-diagnostic.log.

There are 741 machine stack slots: 631 default 8-byte slots, one default 1-byte slot, one default 88-byte slot, 76 default 2-byte slots, 31 8-byte spills and one 4-byte spill. Their stored sizes total 5541 bytes; frame allocation uses 5696 bytes. The optimized IR contains 720 allocas: 60 iterator structures, four i8, 579 i64, one 88-byte array and 76 i16. The machine body has no named subprogram calls.

Instruction evidence uses one-based MIR body instruction ordinals, not bytecode instruction indices. Machine instruction 3 in bb.0..thread stores at r10-5688; instruction 4 stores at r10-5472; instruction 16 stores at r10-5448 with generated source line 165. The first compiler diagnostic also names line 165, ARM64_SIM_ENTRY_RAW(ctx). The JSON evidence retains these instructions; generation-summary.json hashes the ordered MIR.

No new B exists: zero bsame comparisons, vindex claims or loads. The earlier B at de4b93ea1d retains its refusal at B36012, processed 16777217, caller/helper frames 464+40 bytes, rounded chain 544 bytes. No new checker verdict is recorded.

Counts before -> after, carried forward without a census refresh: bcc 23/23 -> 23/23; cilium 28/28 -> 28/28; katran 1/1 -> 1/1; otel 6/13 -> 6/13; tetragon 66/115 -> 66/115; Tracee 140/169 -> 140/169; arm64 264/349 -> 264/349; named 0/1 -> 0/1.

The unlanded aframe261 candidate chain was saved and its worktree removed with wt.sh drop. Saved patches: /workspaces/kprog-raw/worktrees-saved/kprog-aframe261-20261206T235009Z. Candidate commits in order: 913762a97e, fd0021e12b, fee5db95f9, c47950acae, bb7c1e8d45, ea1e732250, 330214eed8. No production change was landed. No background process remains from this step.

Exact next step: restore the seven candidate commits in order in a fresh coordinator-managed task worktree. Inspect the 579 i64 and 76 i16 optimized-IR allocations and their machine stack lifetimes in /var/tmp/kprog-tmp/aframe261/final-ordered.mir; reduce the persistent scalar/tag stack storage while preserving native register reconstruction and P semantics. Generate only this named request with that worktree, measure each rounded call chain against 512 bytes, compare any new B with the retained B using bsame.py, and claim before its first checker load. Land only a named gain. The completed step's measured blocker is the 5696-byte frame at object emission.
