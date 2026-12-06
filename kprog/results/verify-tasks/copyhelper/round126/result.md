copyhelper126 — residual move candidate verdicts

Source and verification code: 74134bdd449cba86c6efd66358e49c30e7ea74ba; production proof change 8388da9e66. The completed copyhelper125 pipeline exits generation=0, load=0, pipeline=0. Both named requests generated successfully from a clean, unchanged source identity. bsame reports different against B at 401e7dc2d1 for each request. Both generated objects have a 512-byte entry frame and no helper frame.

post-fg2gAp: one ordinary load, refused at B125895 / P0x4778 after 16,777,217 processed instructions (limit 16,777,216), stack 512 bytes, max_states_per_insn 14, total_states 1,193,863, peak_states 2,871. The ordinary verdict is indexed under copyhelper125, canonical B digest 375e5080784128bfcfe9019a7fd9d0241a44c3f3ac705fe3af6170a249624f4f. vlog-summary.tsv retains the checker summary.

post-vGBOlO: zero ordinary loads. The pipeline claim was busy while its identical peer was reserved. A read-only vindex lookup now returns match=true, verdict=refused, matching_loads=1, task=copyhelper125. post-vGBOlO.lookup.json preserves that retained decision.

Instruction evidence: B125895 tests the modeled memory tag after the byte read in X86_OP_TEST_MEM_IMM; BTF maps it to source line 14252. Native P0x4778 is testb $0x1,0x20(%rsp), followed by P0x477d jne 0x47cc. This is the residual-count low-bit test. instruction-evidence.json and line-mapping.json preserve the mapping. The prior B at 401e7dc2d1 remains refused at B104931 / P0x463d. The changed stopping instruction establishes where the new run reached its processing limit; the final stop alone does not identify which state classes account for aggregate growth.

The task's diagnostic branch was conditional on a refusal at the same P0x463d. The new stop is P0x4778. This session performs zero ordinary loads and zero diagnostic captures; it records the completed pipeline's one ordinary load and resolves the duplicate through the index.

Counts before -> after (retained scope, no census regeneration): named x86 Tetragon 0/2 -> 0/2; copy/fill cohort 33/43 -> 33/43; x86 Tracee 7/8 -> 7/8. No production change landed and no new production commit was made in this session.

Candidate commits saved, unlanded:
- ababb8c3d3 Prove invariant-count residual copy indices across native tail paths.
- 3331e95607 Cover residual copy reconstruction and native entry counterexamples.
- 401e7dc2d1 Keep residual index reconstruction in the entry renderer.
- 8388da9e66 Prove residual copy move indices on every reaching native path.
- 74134bdd44 Check residual move identities and counterexamples.

wt.sh drop copyhelper124 saved the candidate patches to /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper124-20261206T080731Z and removed its worktree. The generation scratch directory is empty; retained objects, generation records, load logs, and index records remain under /workspaces/kprog-raw/copyhelper125. No background job remains from this step.

Exact next step: restore the saved candidate in a fresh task worktree, then take one diagnostic capture of the already indexed B at 74134bdd44 with the xlsframe13 capture runner adapted to a fresh output directory. Measure state classes at P0x4778 and the residual-copy paths before choosing a further semantics-preserving lowering change; retain the existing ordinary refusal without another ordinary load. Any changed B then receives bsame comparison, frame accounting and the vindex claim/add protocol once. Landing blocker: neither named request gained acceptance. State-growth attribution is still open.
