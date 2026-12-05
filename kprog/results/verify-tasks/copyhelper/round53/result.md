# post-7iw23e return instruction evidence

The named step ends with a recorded cause and instruction evidence. B2686 has no missing function target: it is the explicit invalid-return branch emitted by ARM64_SIM_A64_RET_TO for native ret P0x1130. ELF instruction bytes are 85 00 00 00 ff ff ff ff (src 0, immediate -1), with zero code relocations at B2681..B2688. The object defines one function; no helper body was dropped at this call. instruction-evidence.json records the object hash, instructions, source mapping and symbols.

The debug line maps B2686 to generated trusted_arm64.bpf.c:13361, ARM64_SIM_A64_RET_TO(ARM64_X30, ARM64_SIM_RET_CASES_1130). That return-case macro is empty. kprog/formal/c/VerifierCallShaping.h:26-41 retains the invalid-return path. kprog/arm64/arm64_sim_local_bpf.h:1804-1812 emits call -1 explicitly on that path. The checker has R1=0 at B2684 and R2=0 at B2685; the successful terminal-return branch requires R1=0 and R2=10 (RETURN). The generated program saves X30 with STP at SP+192 and restores it with LDP at SP+192 before this ret. The observed return tag is scalar 0.

The existing B at 14d05c5cc90bd4a05b06fa7f897c9584f8360003 remains refused: B2686, 17,698 processed instructions, frame 448. Round52 commits its already indexed verdict. This session used read-only lookup, source rendering and ELF inspection: zero B generation, zero loads, zero production changes. Verification tooling for the retained load: c65d03ba6587a59916d4e33853e8757c12664b10.

Counts before -> after, carried forward from round47 and the task prompt: copy/fill cohort 32/43 -> 32/43; arm64 Tracee 25/31 -> 25/31; arm64 Tetragon 0/2 -> 0/2; x86 Tracee 7/8 -> 7/8; x86 Tetragon 0/2 -> 0/2. This receipt adds no acceptance.

Next problem: trace preservation of the saved X30 value and tag through the native stack stores and packed-tag lowering, starting with kprog/verifier_shaping.py, kprog/verifier_range_shaping.h, kprog/formal/c/VerifierCallShaping.h and kprog/arm64/arm64_sim_local_bpf.h. Keep the existing invalid-return verdict. The current instruction needs return-tag provenance investigation rather than function-call relocation repair.

The candidate worktree was saved and dropped with wt.sh drop copyhelper48 at 2026-12-05T10:45Z. Its candidate head is 14d05c5cc9. Saved patches: /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper48-20261205T104532Z/ (12 patch files including uncommitted.patch). The coordinator can restore the candidate chain into the next task worktree. Start from instruction-evidence.json, round52/verdict.json and /workspaces/kprog-raw/copyhelper52/render52.py (adjust its worktree and output paths). Raw results remain under /workspaces/kprog-raw/copyhelper48/ and copyhelper52/.

No background generation or load was started by this session. No job is awaiting completion. The remaining blocker is the scalar tag on X30 at the terminal return; no emission-only correction was landed.
