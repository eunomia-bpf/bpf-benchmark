# x86 32-bit comparison source identity

This session completed the B-side cause diagnosis for post-2m5FnS, post-rgPk8n and post-FThtYp. The inspected master was 90e302c1e4. The retained objects and logs are the xrange3 candidate 1bc27b4b6a batch; their verification-tool commit is c6db3ef927932077af2c9cbe7b9507c483d222f9. The first view was coordinator/tools/vlog.py on each of the 17 retained logs. The committed summary and log hashes identify that evidence. No B was generated or loaded in this session. No production change was made.

| Application | Retained accepted before | Retained accepted after | Named requests |
|---|---:|---:|---:|
| Tracee | 0 | 0 | 15 |
| Tetragon | 0 | 0 | 2 |

These are named-request counts carried from xrange3, not a fresh application census or measurements of 90e302c1e4. The original census at 20261203T1140Z remains Tracee 39/165, Tetragon 50/116, total 183/385. The other applications were not checked here.

## Completed B-side diagnosis

post-rgPk8n: P0x1369 compares EBX with 0x7cfe; P0x136f exits on unsigned above; P0x1371 stores one byte at R14+RBX+138. B74369 loads RBX from fp-256 with scalar id=313, range 0..65535. B74370..74371 perform left/right shifts by 32. B74375 narrows the shifted value to 0..31998. B74376 reloads fp-256 with id=313 and its original 0..65535 range. B74377 adds 138, B74388 adds event_data_map, and B74718 refuses the byte store with off=65673, map value_size=32536; processed 6592. The range narrowed on the shifted comparison operand does not narrow the original wide source used by the access.

post-2m5FnS: P0xf21 compares R15D with 0x7cfe; P0xf28 exits on unsigned above; P0xf2f stores one byte at RAX+R15+138. B40519 loads fp-352 with scalar id=269, range 0..65535; B40524..40525 shift it; B40526 narrows that temporary to 31998. B40551 reloads fp-352 with scalar id=270 and range 0..65535. B40556 adds 138 and B40901 refuses the byte store with off=65673, map value_size=32536; processed 8562. Its preceding provenance/tag operations are retained in the guard excerpt.

post-FThtYp: P0x2d63 compares EBX with 0x7cfe; P0x2d69 exits on unsigned above; P0x2d6b stores one byte at R14+RBX+138. B204249 loads RBX into R7 with scalar id=354 and range 0..65535; B204256..204257 shift its R1 copy. B204264 narrows the temporary to 31998. B204265 copies the original R7 back to R1 with range 0..65535. B204271 adds 138, and B204605 refuses the byte store with off=65673, map value_size=32536; processed 28019.

For each recorded path, the wide source already has zero upper bits (the checker records 0..65535 before the guard). The existing P guard would bound the byte offset by 31998+138=32136. B instead presents a maximum of 65535+138=65673. This is range/identity information loss in B, not evidence that P needs a new guard. The implementation entry is pass 2 in kprog/verifier_shaping.py, with the x86 comparison reads in kprog/x86/x86_sim_local_bpf.h: X86_SIM_L_EXEC_CMP_STEP calls X86_SIM_L_READ_REG_WIDTH_SHIFT; formal/generated/x86_reg_read.h and x86_width.h define its lane and mask operations. This session establishes the lost identity in final B; it does not attribute the shifts to a particular LLVM pass.

The six requests mapped by xrange3 to P0x1f86 remain assigned to the landed scale-one store-address provenance change 90e302c1e4 for subsequent generation. The other eight requests remain pending P-side/B-side cause classification. Native excerpts for several of those requests were collected under /workspaces/kprog-raw/xrange4/; none is classified as a P-side defect by this receipt.

## Continuation

Start from result.md and the three *.guard-state.txt, *.refusal-state.txt and *.P.txt files here. All 17 retained verdicts remain in inventory.tsv. Raw diagnosis scripts and additional native excerpts live in /workspaces/kprog-raw/xrange4/. There is no external blocker.
