# arm64 capacity normalization through LLVM

The named Tracee cohort retains 2/3 acceptances. post-BYpc61 and post-JKA8lH keep their recorded verdicts. post-xKDiTz is the only generated request.

At restored commit 00896bf19e (43ce06ab80 reapplied), generation completed in 190.1 seconds and bsame reports the retained executable key 4fabf59f63085a45db2ff7fde7d454a73391e55a865bc01a241687d97463fece. It retains its refusal at the processing limit with a 288-byte stack, with zero new loads. Retained source: 92e38ce3ba; retained B and log paths remain in agenerr65's records.

At native 0x3c78, generated C line 48887 has both empty barriers, the input mask and the final result mask. Frontend IR retains these operations. Memory typing changes tied empty templates to LLVM freeze in normalize_live_integer_identities (packet_bounds_ir.cpp:123). The before-MIR's optimized IR contains only the subtraction and final mask. This identifies the normalization-loss stage before unchanged B21260-B21264.

Candidate b7a4647f2f uses the existing ALU32 self-move template around the C mask. Native compilation's existing self-move translation preserves the same bits. Six matcher cases and 624,288 arithmetic cases pass. A focused run through memory typing and backend code generation retains two mask operations and two scalar self moves, with zero branches. Draft 9b35624057 was superseded before any load because the native compiler does not translate its literal mask template.

The completed agenerr65 diagnostic was reused. Generated C, unoptimized/frontend/bounds bitcode, before-MIR and commands are retained in /workspaces/kprog-raw/agenerr66/restored-intermediates.tar.gz (62.5 MiB); analysis excerpts are included here. Final generation and completion pipeline are active as recorded in background.json and result.md. Only a changed B with a newly reserved index claim receives its first load. The pipeline lands when the named request gains; otherwise it saves and removes the task worktree.
