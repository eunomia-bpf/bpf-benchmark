Tracee request post-xKDiTz: named cohort 2/3, request 0/1. The retained diagnostic of candidate 7358d28a0d recorded 671 visits at B26601–26604, native P0x4ba4 (`ldr x20, [sp, #40]`), where the stack-tag normalization branches on saved scalar tags. The candidate restores the saved bounded-fill lowering and expresses the normalization with unsigned arithmetic. The expression maps exactly the two saved scalar tags to zero and preserves every other byte tag. Exhaustive checks cover all 256 tags in packed and scalar metadata modes with sanitizers.

Generation, comparison against the retained object, and a first verdict for changed bytecode are the next step.

The first generation and conditional first-load workflow are active; see result.md for process IDs and exact continuation. Candidate source 5f6dbc66afc50392a7d6376efe89dfafee7173a3.
