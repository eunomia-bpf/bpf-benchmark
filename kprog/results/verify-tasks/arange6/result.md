# Continuation

Landed fd0ad57218: post-BCcnzN and post-j1Jnx6 accepted. Named Tetragon 0/31 -> 0/31; Tracee 0/13 -> 2/13. The remaining 42 refusal records are in cohort.tsv and are not classified as P-side.

Next step: preserve the zero-extended W scalar across its checked comparison and widened address for post-7Jk1zZ and post-JJoagQ. Start at Arm64RangeProvenance.append_compare_range in kprog/verifier_shaping.py and /workspaces/kprog-raw/arange3/source.patch. The prior 18-line materialization used a 64-bit temporary and reached stack writes below -512; test a word-width representation. Retained logs: /workspaces/kprog-raw/arange3/verdicts/*post-7Jk1zZ.log.gz (B139232, -616) and *post-JJoagQ.log.gz (B139810, -608). Native bounds are P 0x178..0x184 and 0x12c..0x138 in their proof objects.

For post-X3O2c5/post-dAr0f5, start from arange3/refine4/verifier-summary.tsv and source4.patch: the shifted comparison skips an unrelated CSEL; later candidates reached the 512-byte frame limit. For the 15 Tetragon process-event/execve requests, inspect the relationship between buffer_heap_map source offset and remaining-copy length; the checker combines separately tracked offsets 4095 and 4088. This does not establish a P-side defect.

No generation or load from the landed step is running. The pre-existing arange3 HTTP transfer server remains available. Further continuation state is appended below if work proceeds.
