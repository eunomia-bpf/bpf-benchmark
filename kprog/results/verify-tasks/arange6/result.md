# Continuation

Landed fd0ad57218: post-BCcnzN and post-j1Jnx6 accepted. Named Tetragon 0/31 -> 0/31; Tracee 0/13 -> 2/13. The remaining 42 refusal records are in cohort.tsv and are not classified as P-side.

Next step: preserve the zero-extended W scalar across its checked comparison and widened address for post-7Jk1zZ and post-JJoagQ. Start at Arm64RangeProvenance.append_compare_range in kprog/verifier_shaping.py and /workspaces/kprog-raw/arange3/source.patch. The prior 18-line materialization used a 64-bit temporary and reached stack writes below -512; test a word-width representation. Retained logs: /workspaces/kprog-raw/arange3/verdicts/*post-7Jk1zZ.log.gz (B139232, -616) and *post-JJoagQ.log.gz (B139810, -608). Native bounds are P 0x178..0x184 and 0x12c..0x138 in their proof objects.

For post-X3O2c5/post-dAr0f5, start from arange3/refine4/verifier-summary.tsv and source4.patch: the shifted comparison skips an unrelated CSEL; later candidates reached the 512-byte frame limit. For the 15 Tetragon process-event/execve requests, inspect the relationship between buffer_heap_map source offset and remaining-copy length; the checker combines separately tracked offsets 4095 and 4088. This does not establish a P-side defect.

No generation or load from the landed step is running. The pre-existing arange3 HTTP transfer server remains available. Further continuation state is appended below if work proceeds.

## Running word-width continuation, 2026-12-04 04:43 UTC

Task worktree /var/tmp/kprog-worktrees/kprog-arange6 remains at base dd3480d23c34a501a90cc00ec9212515f0084ac8 with an uncommitted 18-line pass-2 candidate in kprog/verifier_shaping.py. Its patch and source hash are saved in /workspaces/kprog-raw/arange3/word6/source.patch and source.json. It materializes the already zero-extended W value as __u32 through a word-register constraint before the existing CMP and widened address use. Matcher alternate-entry checks and 262151 value/branch/address inputs passed; checks.json records them.

Generation supervisor PID 3520843 is running /workspaces/kprog-raw/arange3/word6/generate.sh with two workers for post-7Jk1zZ and post-JJoagQ. Expected completion about 2026-12-04 04:55 UTC, an estimate. Poll word6/gen.log and gen.rc. These candidates have no load or vindex claim yet. No arm64 timing run was started.

Next concrete command after generation: python3 /workspaces/kprog-raw/arange3/word6/pack.py < /dev/null. It compares with retained B and claims only a different, unrecorded B. The matching spark1 driver.py and transfer packs use /home/yunwei37/kprog-verify/arange3/word6. The previous minimal6 guest is shut down with driver.rc=0. After first-load verdicts are returned, run pack.py to record them. Land arange6 only on a gain with the existing two Tracee acceptances retained; otherwise save/drop arange6 and record the exact next refusal. The worktree's three-hour TTL ends around 07:42 UTC; its saved patch remains on the PVC if reaped.
