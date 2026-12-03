# arm64 loop-exit ordering

The arm64 B backend uses the shared pre-PEI MIR loop-exit ordering from e2bca3af99. Conditional predicates are inverted and their two destinations exchanged; the control-flow edges are preserved. Compilation retains arm64 B optimization level O2. The same ordering is used by direct and brokered generation.

Design: kprog/docs/design.md compilation pipeline step 2 specializes the faithful interpreter to P, compiles B, and submits B to the stock checker. The new backend dependency is included in arm64 source identities.

The before counts are the retained 325-program arm64 baseline. Each after verdict uses current-candidate B and one per-program load. Identical native bytes, entry and complete metadata reuse completed generation; aliases.jsonl records each reuse. Active compilations are retained. counts.tsv reports completed loads by application; objects.tsv records B digests and the number of reordered exits. source.txt and verification-tool.txt identify generator, checker tooling, kernel and loader. Raw logs are retained in verifier-logs.tar.gz. The affected 16 requests precede the rest of Tetragon; remaining applications follow the production commit.

The affected phase has 16 refused requests. Fourteen generic_kprobe_process_filter requests reach pointer-arithmetic refusals; execve_map_update and execve_send reach the jump-complexity limit. Application generation is active. The retained LLVM stack samples place the large MIR jobs in constant parsing and metadata SlotMapping copies. Parser-only memory-annotation probes were sampled and ended; their transformations are absent from the production candidate.

The broker backend command is resolved on the compiler host. The direct-host command is unchanged. broker-backend-resolution.json records the resolved executable, its digest, the successful version command and both candidate patch digests. initial-applied.patch records the initial host-generation candidate; applied.patch also corrects host-side resolution for brokered compilation.

The timestamped handover-state.json records application generation in progress, 16 completed affected loads and the active writer process. The source candidate remains under that writer lock until the existing job completes its application check and commits, or restores its hunks on failure. Its remaining-application generation and loads follow the production commit. The symbol-reference parser probe was diagnostic only and is absent from the source candidate.

The writer ended at Thu Dec  3 00:46:24 UTC 2026 with exit code 130. Its source hunks were restored. Generation retained 93/114 Tetragon artifacts, and the 16 affected stock-checker refusals remain the completed loads. The application-wide and all-program checks are unfinished. The updated handover-state.json verifies that the writer and generation batch have exited; the leftover cache helper was stopped. No production change was committed.
