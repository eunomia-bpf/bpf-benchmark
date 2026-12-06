# Tracee byte-tail candidate first-verdict collection

Request post-xKDiTz, entry trace_ret_vfs_writev_tail, arm64. B at candidate 7358d28a0d279cbc6fa29e53e778191aa635efad was refused in the first 16 GiB Spark guest load started by agenerr94-2 under the existing agenerr92 reservation. The completed pipeline collected the archive, indexed the refusal and committed the load evidence in 8edbd3a694d72d3ea3518ac36ba1cac779d26890. This task performed a read-only index lookup and collected the instruction mapping; it generated no B, made no claim and performed no load.

Tracee named cohort: 2/3 accepted before, 2/3 after. Request post-xKDiTz: 0/1 before, 0/1 after. The prior bsame comparison reported different executable bytecode. Source and verification commit: 7358d28a0d279cbc6fa29e53e778191aa635efad. The candidate remains saved and unlanded.

The checker reached its processing limit after 16,777,217 processed instructions. The first reported cutoff is B26322, `r7 = *(u64 *)(r10 - 0x8)`, with stack depth 288 bytes. Retained DWARF places it at generated C line 58700, within label arm64_l_4ae4 at line 58696 and before arm64_l_4af0 at line 58734. Their B byte offsets are 0x335c0 and 0x336e0; B26322 is at 0x33690. Native P offset 0x4ae4 is `ldr x8, [x8]`. These are instruction-location evidence for a processing-limit refusal; they do not establish a type error at that load. instruction-evidence.json retains the neighboring native instructions and exact mapping method.

Pipeline and finalization markers both say complete. PIDs 412739 and 410694 were absent when inspected; collection.json records that check and the retained index key. No task worktree was needed for this receipt.

Next: use the arm64 agenerr21 diagnose.py/analyze.py capture path once for this retained B to measure state visits around B26322/native P 0x4ae4. Use that histogram to choose a semantics-preserving compiler change. Keep this indexed refusal attached to its B; only a changed B receives a first verdict. Blockers: none for the collection step.
