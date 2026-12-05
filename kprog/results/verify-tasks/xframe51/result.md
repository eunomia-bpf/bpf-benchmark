# Auxiliary frame entry-value provenance

The named entry-value analysis is complete. Production changes landed: 0. New loads: 0. Named accepted counts: Tracee 0/1 -> 0/1; Tetragon 0/1 -> 0/1. Whole-application census counts were not refreshed.

Candidate 8a720d46a6a48ee411303e8034f49fdae18b2baf generated the retained two pilots. bsame reports the same B as xframe48 for both requests, so their recorded verdicts remain attached to those objects. Object frames: Tracee post-MtIuQx 640 B; Tetragon post-6yvtCV 728 B. Neither qualifies for the requested frame-fit load. The unchanged objects receive zero new loads and no new verdict claims.

MIR byte analysis at that candidate reports:

| Application/request | Direct-byte CFG peak | Entry-live bytes/cells | Entry-live bytes also live at peak |
| --- | --- | --- | --- |
| Tracee/post-MtIuQx | 572 B | 240 B / 30 | 232 B |
| Tetragon/post-6yvtCV | 692 B | 400 B / 50 | 400 B |

Every one of these 80 entry-live cells maps to a private `alloca ptr` in the embedded LLVM module. None has a pointer store in the entry block. These are the interpreter's tagged stack-value representatives, declared without an initializer by X86_SIM_L_SV_DECLARE; they are not values supplied by P's caller. X86_SIM_L_SV_SAVE_ONE writes a representative before setting its tag. X86_SIM_L_SV_READ_ONE consults the tag before reading the representative. Syntactic CFG liveness nevertheless propagates their read-before-definition paths back to entry.

The committed per-cell JSON identifies its alloca, every-cell store/load totals, example store instructions, source-root families, the first read and its conditional predecessors, and the machine entry-read witness. Source dependency walks completed without truncation. Tracee's 30 cells have 1,956 pointer stores and 11,281 pointer reads; Tetragon's 50 have 3,555 stores and 12,518 reads. Store-source families include scalar-to-pointer representations, reads of other auxiliary cells, other memory reads and calls. This is not a set of uniform immutable P-memory locations suitable for a blanket reload substitution.

Concrete witnesses: Tracee cell 494 is LLVM %496, first read in block 925, reached from block 922 only when the low nibble of tag word %493 equals 10. Its first textual store is `store volatile ptr %6114, ptr %496` in block 6608. Tetragon cell 277 is LLVM %279, first read in block 1313, reached from block 1310 only when the low nibble of tag word %275 equals 11; its first textual store is `store volatile ptr %.fr168972, ptr %279` in block 4254. These are textual witnesses, not an execution-order claim.

The B compiler's normalize_private_stack_accesses in kprog/x86/packet_bounds_ir.cpp accepts known struct arena allocas. Its check rejects these scalar pointer allocas. Consequently their volatile reads survive into machine code, including reads with dead destination registers; that contributes direct syntactic cell pressure. The source compiler's normalizePrivateStack in kprog/x86/compile_sim_ir.cpp has the same struct-only check. This session changes neither compiler path.

The candidate was saved and its task worktree removed with `wt.sh drop xframe50`. Saved patches: /workspaces/kprog-raw/worktrees-saved/kprog-xframe50-20261205T100705Z/. The original candidate commit is retained by those patches; it has not landed. Raw evidence is /workspaces/kprog-raw/xframe51/. No background generation, analysis or load remains running. Rebuildable xframe50 compiler intermediates are removed after evidence capture; retained B and logs stay on the PVC.

Exact next step: create a fresh task worktree from master, inspect normalize_private_stack_accesses in kprog/x86/packet_bounds_ir.cpp and X86_SIM_L_SV_DECLARE/SAVE_ONE/READ_ONE in kprog/verifier_range_shaping.h, and establish whether the private nonescaping pointer representatives can enter ordinary scalar replacement in B's compilation. Preserve P's source-memory reads and externally observable accesses. Start with the 80 per-cell witnesses here and the saved xframe50 patches. If that change is supported, implement it in the B path, generate only post-MtIuQx and post-6yvtCV, measure their frames, compare the executable B with the retained objects in object-comparisons.json, and claim/load a changed frame-fit object once. The rest of the frame cohort follows a landed pilot gain.

Blocker to landing: both measured object frames remain above 512 B. No production patch in this session establishes a lower frame. The task's alternate completion condition, recording the frame cause with entry-value evidence, is satisfied.
