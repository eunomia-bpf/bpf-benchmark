aframe267: source-line debug sharing measured; two fresh frontend allocation failures; no landing.

Saved source commits:
9db92a735d Share scalar-store debug locations by source line (restores bc64e1d3ca).
f99dda5f1d Check emitted BTF line record preservation (fixture only).
b11e9875bc Retain native boundary labels without frontend temporary names.

Relative to initial master c19b0718ab: production 1386 additions / 51 deletions, fixtures 1173 additions, freeze evidence nine additions. Design pipeline step 2 compiles the faithful specialized interpreter before ordinary static checking. Debug columns are omitted; full debug types and line information remain. Temporary frontend value names are discarded, and automatic region selection restores native boundary names from DILabel metadata. No production change landed.

Focused scalar-store fixture: 2049 stores; distinct store debug locations 2048 -> 1, alias metadata nodes 2 -> 2, composite debug types 3 -> 3. Stripped LLVM instructions and emitted .BTF bytes match. .BTF.ext retains line records. A nameless-IR fixture restores arm64_l_123 with unchanged stripped code. All 82 region fixtures agree on 65536 inputs each at O0/O2.

Fresh post-5VMIVk at 9db92a735d: generation error after 110.8 s under 6291456 KiB; driver 1, frontend 134, allocation at Value::setValueName / Value::setNameImpl from EmitBranchOnBoolExpr. The preprocessed input is 511475588 bytes; 69 expanded source lines exceed 100000 bytes, maximum 114308 bytes. These are source measurements, not checker instructions.

Fresh post-5VMIVk at b11e9875bc: generation error after 106.6 s under 6291456 KiB; driver -6, LLVM reports out of memory during IR generation of compound statements at trusted_arm64.bpf.c:51575, deepest reported column 17884. This attempt contains no allocation call frames. Full diagnostics and exact commands remain in frontend-names-failure.json and generation.log.

Neither attempt produced B. Zero frame or BTF measurements for the full request, bsame comparisons, index claims, loads or new verdicts. The current exact-request index scan has zero records for the 20 named requests. The other 19 requests were not generated. Earlier verdicts remain attached to their B and source commits.

Inherited census counts before -> after, with no census refresh: bcc 23/23 -> 23/23; cilium 28/28 -> 28/28; katran 1/1 -> 1/1; otel 6/13 -> 6/13; tetragon 66/115 -> 66/115; tracee 140/169 -> 140/169; total 264/349 -> 264/349.

No background jobs remain. The worktree is saved and dropped before the receipt commit. Blocker: full frontend generation still exceeds the specified address-space bound before region partitioning can run.

Exact next step: Restore saved b11e9875bc in a fresh task worktree. Measure AST, instruction and local-debug metadata allocation for the expanded native operation at trusted_arm64.bpf.c:51575:17884 using a bounded source prefix or fixture. Reduce the measured frontend allocation while retaining full BTF types, source lines and DILabel native boundary identity; region outlining currently starts after this failed frontend stage. Then generate post-5VMIVk within 6291456 KiB. Only after a complete B exists, measure every 32-byte-rounded call chain, compare with any retained B using bsame.py, claim and load a reserved changed B once in a 16 GiB Spark guest, add its verdict and land on a named gain; continue the other 19 named requests afterward.

Saved worktree commits and patch: /workspaces/kprog-raw/worktrees-saved/kprog-aframe267-20261207T002942Z
