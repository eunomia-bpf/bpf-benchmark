# Completed range-tag candidate

Candidate ee0dd7b5d62ca61b5a216728ebbd64ce9a15723e remains unlanded. Production delta: +52/-13 lines; freeze evidence: +2 lines. Tetragon named cohort: before 0 accepted / 14 refused; after 0 accepted / 14 refused.

Generation completed. bsame.py reports different B from xtetlimit6/gen. This changed B received one claimed stock-checker load and an indexed refusal, at B64357 after 16,777,217 processed instructions. Frame: 496 bytes; rounded chain: 512 bytes. BTF line information maps B64357 to P 0x22f0, the 32-bit XOR of R8 and RDX (generated C line 7095). xtetlimit6 B remains refused at B59876/P 0x2224. Each verdict stays with its own B and source commit.

The fill's scalar-tag erasure is now one range update rather than one per byte; filled bytes and released-stack observations retain the existing store primitive. Copy operations retain per-byte tag propagation. Tests passed: 287,776 range-erasure cases and 6,336 compiled old/new fill cases. See check_range.py, check_fill.py and their JSON records. Source provenance includes the verification-tool hashes.

Exact next step: restore ee0dd7b5d6 in a fresh task worktree. Use /workspaces/kprog-raw/xlsframe13/diagnostic/run.sh and its state_log.c for the permitted single state diagnostic of this B (no such diagnostic has run for this B). Start at B64357/P 0x22f0 to measure which incoming values or packed tag states keep paths distinct after the fill, then make the next semantics-preserving lowering change. Retain this indexed verdict; never load this same B again for acceptance. Generate and compare only a changed candidate before a new claim/load/add.

Start files: /workspaces/kprog-raw/xtetlimit7/{refusal-mapping.json,map_refusal.py,trusted_x86.bpf.c,source.json,frames.json,comparison.txt,add.json,load.py}; retained B under gen/; checker log load/x86_kvm_corpus_20261201_164031_677736-post-13aOPX.log.gz. Production files: kprog/formal/c/VerifierLoopShaping.h and kprog/x86/x86_sim_local_bpf.h. No pending jobs or outstanding claims remain. The task worktree is dropped after saving its candidate.
