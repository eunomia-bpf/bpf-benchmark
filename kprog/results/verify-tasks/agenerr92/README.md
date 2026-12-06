# Tracee bounded fill byte tail

Request post-xKDiTz; Tracee named cohort before: 2/3 accepted, request 0/1. Restores candidate 28409f085e and replaces its byte-tail loop with seven conditional volatile byte stores. The exact zero-to-seven-byte prefix retains the native fill value and memory extent. No checker configuration changes.

The complete helper comparison passed 131,072 cases under address and undefined-behavior sanitizers: all masked lengths, eight alignments, four byte values, unchanged prefix/suffix guards, return and output values. Generation and a changed-bytecode first load are the next step.


Final verification: B at 7358d28a0d279cbc6fa29e53e778191aa635efad is refused; processed=16777217; first refusal instruction=B26322. bsame: different: rel .relkprobe/trusted sec kprobe/trusted. Shared-index claim status=1; mode=one-changed-B-load. Tracee named cohort 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. Verification source commit 7358d28a0d279cbc6fa29e53e778191aa635efad. One generated B, one comparison, one claim and at most one changed-B load; retained requests were not regenerated or reloaded.

Next: Restore saved production 7358d28a0d279cbc6fa29e53e778191aa635efad; inspect B26322 and its DWARF/native location for post-xKDiTz at processed=16777217. Preserve this indexed verdict; generate and first-load only a changed B.
