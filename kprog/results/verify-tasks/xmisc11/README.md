# Tracee single-function copy-loop follow-up

Session xmisc11, continued in the retained xmisc10 worktree from `d3e1afc806a868a589f846b44920075e72ad9dc8`. Finished 2026-12-03T16:02:36.404746+00:00. Raw files: `/workspaces/kprog-raw/xmisc10/`; predecessor files: `/workspaces/kprog-raw/xmisc8/`.

Scoped Tracee counts: 3/4 accepted before, 3/4 after. Gains 0, losses 0. post-Fd6x8u, post-JV8ZuE and post-MbcWYu retain their accepted objects. The earlier post-MbcWYu change is already on master in `d3e1afc806` (bounded fill). No new production change is landed in this session.

The session generated 32 per-request objects across eight source candidates. Canonical comparison retained 25 outcomes without another load, including the final-repeat object identical to the repeated object. Seven distinct new post-xphN8u objects received one load each. Four have checker refusals and three have rc=-9 load terminations without a checker verdict. records.jsonl binds each source patch, B digest, generation and load. All named requests are Tracee; no all-application census is claimed.

| Candidate | Outcome | B index | Processed | P instruction or region |
|---|---|---:|---:|---|
| peeled | analysis limit | 105961 | 16777217 | P0x15cf native fill call |
| simplified | analysis limit | 78068 | 16777217 | P0x2150 mov rax,[rdi+8] |
| shared | pointer += pointer prohibited | 127434 | 16262 | P0x29e4 byte store [rax+rbx] |
| typed-shared | map pointer plus unbounded-min scalar | 68170 | 18617 | P0x1bca byte store [rdi+r10] |
| repeated | load terminated, rc=-9 | none | none | P0x1ae2..0x2742 |
| counted-repeat | load terminated, rc=-9 | none | none | P0x1ae2..0x2742 |
| original-repeat | load terminated, rc=-9 | none | none | P0x1ae2..0x2742 |

The first two candidates preserve the exact native byte-copy count and expose the nonempty-loop fact. The simplified form also uses the existing probe-read helper's zero-on-error contract (`vendor/linux-framework/include/linux/bpf.h:3381`). Host comparisons cover memory, overlapping copies, recovered faults, registers and flags: 552 cases for peeling, 624 for simplification. The common-loop forms preserve the copy body but lose checker type/range information at their later native stores.

The repeated forms recognize six contiguous isomorphic native blocks of 158 instructions / 528 bytes each, replace them with exactly six iterations, and retain every external exit. The copied original instruction region is P0x1ae2..0x2742. 2000 native/rolled CFG traces agree on instruction sequence and exit, including full-depth traces; the external-entry guard preserves P0x1cf2. The first outer representation uses a numeric iterator and the next uses an ordinary fixed-count loop. The last returns the inner copies to the predecessor's original boundary form. The resulting B objects remain distinct; none is loaded twice. Their SIGKILL cause was not captured. The first two guests use 3G and the last uses 5G, with two vCPUs on host CPUs 18-19.

Verification sources: `2bd897813666ac8b475ef08c9d874681cc8c03e8` for kprog/verify; verification.sha256 records the actual scripts, verify-b executable and kernel image. The verification tool, native P, loader, checker and timing paths have no source changes here. p-mapping.txt reconstructs source from each candidate patch in memory and maps its B debug location to the preceding P label; refusal-excerpts.md retains adjacent checker state and branches.

The supported single-function compiler step remains open. No P-side cause is established for post-xphN8u. Existing callback/function-pointer relocation constraints remain as recorded in xmisc7/xmisc8. The three terminated loads supply no new checker verdict.
