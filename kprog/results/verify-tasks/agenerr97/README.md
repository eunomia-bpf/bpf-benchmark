Tracee request post-xKDiTz: named cohort 2/3, request 0/1. The retained diagnostic of candidate 7358d28a0d recorded 671 visits at B26601–26604, native P0x4ba4 (`ldr x20, [sp, #40]`), where the stack-tag normalization branches on saved scalar tags. The candidate restores the saved bounded-fill lowering and expresses the normalization with unsigned arithmetic. The expression maps exactly the two saved scalar tags to zero and preserves every other byte tag. Exhaustive checks cover all 256 tags in packed and scalar metadata modes with sanitizers.

Generation, comparison against the retained object, and a first verdict for changed bytecode are the next step.


Final verification: B at 5f6dbc66afc50392a7d6376efe89dfafee7173a3 is refused; processed=16777217; first refusal instruction=B26658. bsame: different: rel .relkprobe/trusted sec kprobe/trusted. Shared-index claim status=1; mode=one-changed-B-load. Tracee named cohort 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. Verification source commit 5f6dbc66afc50392a7d6376efe89dfafee7173a3. One generated B, one comparison, one claim and at most one changed-B load; retained requests were not regenerated or reloaded.

Next: Restore saved production 5f6dbc66afc50392a7d6376efe89dfafee7173a3; inspect B26658 and its DWARF/native location for post-xKDiTz at processed=16777217. Preserve this indexed verdict; generate and first-load only a changed B.
