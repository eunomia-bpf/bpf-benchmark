# Arm64 Tetragon source-index continuation

Tetragon retained acceptance: 0/16 before, 0/16 after. This session starts from a52566867f27e4019a8dae180518ddd2e9fce08c. The two named representatives are post-BZEDvA and post-JJoagQ. Existing verdicts remain attached to their original objects. Zero checker claims and zero loads were performed; no production change landed.

The current header uses ARM64_SIM_L_STACK_INDEX and ARM64_SIM_L_STACK_INDEX_OPACITY directly; the STACK_ACCESS_INDEX and STACK_STORAGE_AT names from the earlier candidate are absent. A prepared candidate materializes the dynamic source base before each stack-access displacement in the read/write dispatches, using an empty tied operand. Constant bases keep their existing lowering. The proposed lowering preserves addresses, byte operations and tags. Its frame effect remains unmeasured.

An initial candidate script contained a literal newline escape in two macro bodies and its first frontend compilation failed (exit status 135). Its logs and generation identity remain under candidate1/. Only that session-owned candidate process tree was stopped. The header was restored byte-for-byte to master while the baseline's LLVM optimization remained running; no candidate object was loaded. The corrected base-at-use.patch passes git apply --check and is retained as a patch only.

Baseline generation is still running. The required next step is baseline frame measurement followed by applying the corrected candidate, measuring its frame effect, bsame comparison and an indexed first load only when a changed object's rounded chain fits 512 bytes. No measured frame reduction or new acceptance is claimed here.
