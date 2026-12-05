# post-7iw23e candidate i verdict

B generated at 14d05c5cc90bd4a05b06fa7f897c9584f8360003 was loaded once by copyhelper52 and retained as refused. The checker processed 17,698 instructions and refused B2686 (call -1, invalid func); stack depth 448. Verification tooling commit: c65d03ba6587a59916d4e33853e8757c12664b10. verdict.json records the object, context, log, hashes and durable index receipt.

This receipt records the existing load. The receipt session performed zero generation and zero loads. A read-only index lookup confirmed the retained refusal. Current gen.json names 14d05c5cc9; the comparisons file's embedded generation snapshot names fffe571b95.

Counts before -> after: copy/fill cohort 32/43 -> 32/43; arm64 Tracee 25/31 -> 25/31; arm64 Tetragon 0/2 -> 0/2; x86 Tracee 7/8 -> 7/8; x86 Tetragon 0/2 -> 0/2. These cohort counts are carried forward from round47 and the task prompt; this receipt adds no acceptance. No production change was landed.

Next: use round53's instruction/source evidence to trace the X30 return tag at P0x1130.
