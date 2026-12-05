# Active arm64 stack-tag update

The three named Tracee requests are post-BYpc61, post-JKA8lH and post-xKDiTz. The completed agenerr39 generation at cb05d618bc produced the same B as the retained objects for all three, as recorded in retained-records.json. Each retains its existing refusal at 16,777,217 processed instructions. No new load was performed for those objects.

| Application / cohort | Before accepted | Retained after accepted | New candidate |
| --- | ---: | ---: | --- |
| Tracee / three named requests | 0/3 | 0/3 | pending |

The retained capture at 14517c03f7 has 693,783 state records. B27818-B27824 each have 1,327 visits and map to the byte store at P0x3a58, destination SP+0x48+w9. measured-cause.json records the instruction samples and the active macro definition. The candidate's earlier definition was overridden by verifier_range_shaping.h, explaining the identical generated objects.

Candidate be46032e74 changes the active tag-word pointer to ordinary private memory and retains the saved copy-helper implementation. Addresses, masks, shifts and tag values are preserved. Production delta is 220 added / 43 deleted lines across four files; the active-definition correction replaces one line within the retained implementation. The freeze ledger adds four evidence rows. The source syntax check, diff check and commit hook passed. Generation and per-program checking remain pending. The candidate is committed in its task worktree and awaits verdicts before landing.
