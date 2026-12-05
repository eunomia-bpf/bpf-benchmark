# Arm64 Tracee candidate verdict and return-tag evidence

Tracee named cohort: 2/3 accepted before; 2/3 accepted after. post-BYpc61 and post-JKA8lH retain their recorded acceptances with zero generation and zero load. No other application was generated or loaded. Application totals remain with the coordinator census.

The completed agenerr49 pipeline generated post-xKDiTz from source and verification commit c79dc26f12232e44da887e18a893c3e808387a8b. bsame.py reported different bytecode from the retained agenerr48 object. vindex claim returned 1 (reserved); the pipeline loaded this changed B once, then durably indexed its refusal at 2026-12-05T20:39:34.508413+00:00. This collection step generated and loaded nothing. The collect.log records one collected result; all local pipeline processes have finished.

B at c79dc26f12 is refused: invalid func unknown#-1 at B3068, after 1,087,456 processed instructions, with a maximum direct stack offset of 272 bytes in its single executable section. B at 79d96ac6c2 retains its recorded refusal at B5186 after 16,777,217 processed instructions and its 496-byte frame. These are distinct bytecode verdicts.

Instruction evidence: B3066 reads the tag from r10-128; B3067 compares it with 10 and skips B3068 only on equality. The recorded abstract state at B3067 has R1=0. B3068 is call -1. Embedded BTF source line 63870 maps the operation to ARM64_SIM_A64_RET_TO(ARM64_X30, ARM64_SIM_RET_CASES_5048), the return at P0x5048. The source header defines scalar tag 0 and return tag 10. This records a reachable return-precondition failure; it does not establish whether P or its lowering caused the tag mismatch.

The assigned refused-candidate step is complete. Saved the full unlanded chain f46d143b6f, fdb5f8935b, a1e7fb0bb9, 9da2475b3b, e8e759e8c3, c79dc26f12 through wt.sh drop agenerr49, and removed its task worktree. No production change landed. The saved location is in summary.json and /workspaces/kprog-raw/agenerr50/drop.log.

Exact next step: trace X30 return-tag preservation at P0x5048, including its saved-stack word and the fixed scalar-tag clear after P0x2d74. Establish whether the tag loss is introduced during lowering or present in P before changing production source. Preserve this refusal, the standard checker, and the return precondition. The candidate's measured return-tag failure blocks landing; no background jobs remain.

Raw source objects, the result archive, records.json, and the compressed checker log remain in /workspaces/kprog-raw/agenerr49/. summary.json names their exact paths and indexed bytecode identity. instruction-3068.txt, btf-lines.json and refusal-context.txt retain the bounded evidence. The verdict and processed count were extracted with coordinator/tools/vlog.py.
