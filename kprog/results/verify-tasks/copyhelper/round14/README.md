# Copy lowering continuation, round 14

Snapshot: 2026-12-04T08:35:42.071763+00:00. Candidate source 5b5e1ac7e0678b4de6655cfbf2f6a05e83358e2a remains in the existing copyhelper11 worktree. Production changes this session: 0 lines. The round11 objects record source 4ba480d1896c49d07395792ca86753b77bca4222; round12 objects record 5b5e1ac7e0678b4de6655cfbf2f6a05e83358e2a. Each row now records its actual generating source commit. This receipt records completed first loads and pending work. Named-cohort counts follow; application-wide totals remain with the coordinator census.

| Architecture | Application | Named requests | Retained accepted before | Retained plus candidate accepted | Candidate accepted | Candidate refused | Candidate pending |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| arm64 | tetragon | 2 | 0 | 0 | 0 | 0 | 2 |
| arm64 | tracee | 28 | 4 | 4 | 0 | 0 | 24 |
| x86 | tetragon | 2 | 0 | 0 | 0 | 2 | 0 |
| x86 | tracee | 8 | 2 | 6 | 6 | 2 | 0 |

The candidate has four new x86 Tracee acceptances: post-dn41Tr, post-rgPk8n, post-2m5FnS, post-FThtYp. The completed x86 first-load logs were added idempotently to the shared verdict index. post-vGBOlO reuses the equivalent post-fg2gAp B/context refusal without another load. programs.tsv records each object, comparison, context and verdict log. The retained-plus-candidate column includes historical acceptances and unlanded candidate acceptances. It is not a master census.

The x86 post-3EJcuD, post-fg2gAp and equivalent post-vGBOlO candidate programs are refused at B1 for an 8-byte write at stack offset -520. The retained x86 post-LfbSoQ B at 4ba480d189 reaches B144555 at 16,777,217 processed instructions, stack depth 408. The processing limit supplies no semantic type-failure verdict. instruction-evidence.txt contains the instruction context and per-log summaries.

The pending arm64 package driver now skips the four requests with retained acceptances from baseline.json: post-DdXTqg, post-HtW7P2, post-MK9IhI, post-3Uazo3. Their generation was already underway on entry to this continuation; no new generation or load was started for them here. The package uses its existing claim protocol for remaining requests. The adjusted operational script is recorded as package-arm64.py.txt. The previous x86 jobs had already generated and loaded post-ByqAD8; its acceptance remains associated with that candidate B.

Verification-tool commit for the completed x86 cohort: 508fd438b146880fc4b7de0b44b8087745cb7257. Source and verification hashes are retained in /workspaces/kprog-raw/copyhelper6/round12/x86-cohort-identity.json. The generation and first-load drivers remain active. No timing run occurred. Landing awaits the outstanding named-request verdicts. Round14 regenerates only still-refused x86 post-LfbSoQ at 5b5e1ac7e0, with compare/claim/first-load/index drivers under /workspaces/kprog-raw/copyhelper14/. The fresh x86 post-LfbSoQ B at 5b5e1ac7e0 compared same and reused the retained refusal, with zero additional loads. The original arm64 post-tOqwks first load stays with its 4ba480d189 B; if it is refused, generate it at 5b5e1ac7e0 before the final landing decision.
