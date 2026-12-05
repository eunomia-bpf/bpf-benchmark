# Tracee arm64 immutable size-table classification

Named Tracee request post-zxouP5: 0 accepted / 1 refused before and after. Generation produced one changed B; one first load was indexed. Whole-application totals remain with the coordinator census.

The retained byte-tail refusal B13299 at P 0x1e90 used index 48. In P, selector 6 reads immutable table value 1; the byte-tail path then has index 0. The table's native ELF bytes match the recorded request context. Selector 13 has separate size-16/28 handling, selector 15 has size-16 handling, and every other table size is even. source-evidence.json records the native instruction relation.

The candidate preserves immutable table values. B at 231e0e8e0b55cddb289857c2a5f1155443872a73 was refused at B14618 / P 0x1e44: an eight-byte read reaches task_info_map offset 200 in a 200-byte value. The static native suffix permits selector 14, immutable size 88, and source base offset 152; the eight-byte copy first leaves the map at index 48. This source path retains its semantic refusal. No runtime execution was measured. The checker processed 7847 instructions; stack depth was 296 bytes, rounded chain 320 bytes.

Python compilation and candidate whitespace checks passed. The regenerated B differed from the retained B; its claim reserved a first load and its resulting refusal was added to the shared verdict index. The guest used the verification sources at candidate commit 231e0e8e0b55cddb289857c2a5f1155443872a73. Existing verdicts remain with their B and generating commits.

Production landing: none. Candidate commits fd30c61b2b, 8f7819abac, 0443e2e768 and 231e0e8e0b are saved under /workspaces/kprog-raw/worktrees-saved/kprog-atrframe13-20261205T192443Z. The task worktree was removed after the measured-cause endpoint. arm-records.json and new-site-evidence.json retain the B, log, context and index identities.
