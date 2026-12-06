copyhelper143 — private-word interval evidence

Restored the saved lowering chain on master cbdb6e4c82. The generated object retained from copyhelper141 has clean matching generation identities at 1a5f9dd973. Its source and the restored scalar-lowering source have equal blobs. Only the missing post-vGBOlO generation was restarted. Verification launchers match the original candidate; this load used restored source 91fb3cb774, with the unchanged shared guest driver at cbdb6e4c82.

Production candidate commits, restored and unlanded:
1d5d379e1e Retain cursor candidate for progress-add tag analysis
61e2f1749e Specialize progress additions after reaching-definition scalar proof
299b87ba01 Require a CMP without scalar-read recovery before omitting ADD flags
f38c5dcc07 Require a scalar entry tag on reaching-definition boundary paths
460139729d Read proved scalar progress words directly in native comparisons
91fb3cb774 Retain scalar private-word bounds in helper-size reloads

The post-fg2gAp B differs from its retained B at 248e87cd25. Its first reservation and ordinary load completed once, and the index records refused: processed 256,767 instructions, stack 512 B, first refusal B580176 at helper call P0x4792. B580151 is P0x478d, the full-width private-word reload at offset -264. It reads .bss.kprog_stack at map offset 32 and produces scalar(); helper size is subsequently 0..0xffffffff. BTF/source mapping and indexed-verdict.json retain the evidence. Earlier verdicts stay with their objects.

Measured cause: scalar type preservation at the reload does not carry the value interval across a read from map-backed private storage. The next lowering step is to promote the proved private scalar word at -264 to a common SSA value across its comparisons and helper-size reload, after proving no intervening definition or alias on every path. Unknown definitions retain the decoded operation. Native P semantics and the standard checker stay unchanged.

Restored production checks pass: 88 proof nodes close, zero open or pending; tagged-spill, scalar-read-recovery, entry-tag, tagged-store, unresolved-helper and external-entry counterexamples retain their decoded lowering. No additional production change was made and no candidate landed.

Counts before -> after (inherited; no census): named x86 Tetragon 0/2 -> 0/2; copy/fill cohort 33/43 -> 33/43; x86 Tracee 7/8 -> 7/8. The post-vGBOlO B at restored 91fb3cb774 is pending generation. Its earlier B at 248e87cd25 remains refused.

Background jobs: generation PID 31045 (one process, CPUs 12-15, 6 GiB virtual-memory limit); finish pipeline PID 35212. First-load PID 31040 exited 0. Expected generation finish near 2026-12-06T14:04Z, based on the retained 908-second duration, followed by comparison and context-index lookup; only a changed object with a newly reserved key is loaded. Guest loads run outside the generation memory limit. Raw root /workspaces/kprog-raw/copyhelper143 contains generation.exit, pipeline.exit, missing-load.exit, gen/*/gen.json, loads/*.bsame.txt, loads/*preclaim-lookup.txt, loads/load-decisions-post-vGBOlO.json and any first-load records.

Worktree /var/tmp/kprog-worktrees/kprog-copyhelper143 must land or save/drop before 2026-12-06T16:47:11.664507+00:00. It remains for the running generation. All six restored commits are already durable in the shared object store. Raw logs are retained on the persistent volume.

Exact next step: after pipeline.exit appears, read the missing request generation identity, comparison, context lookup and decision; summarize any actual load with vlog.py. A same object keeps its earlier verdict without a load. A context-index match keeps the indexed verdict. If a named request gains, refresh freeze-open evidence rows and land the restored candidate. Otherwise save/drop copyhelper143, clear only its compiler scratch and implement the private-word SSA promotion with all-path no-write/no-alias proof in a new task worktree. Regenerate only requests without retained acceptance, compare and load each changed object once.

Blockers: the missing request's generation is running; neither named request has gained. The first request's next cause is measured and recorded.
