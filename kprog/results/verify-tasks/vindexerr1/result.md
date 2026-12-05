# Load-error classification in the shared verdict index

Completed the named tooling step. Zero generations and zero checker loads. Tracee named request post-TNNfTY remains 0 accepted / 1 refused before and after, from its actual checker load. Application-wide counts were not refreshed.

The live tool is `/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py`; `vindex.py` retains its exact updated source and `vindex.patch` records the production delta: 25 added / 7 removed lines. Add now records observations with no checker output as `load-error`, including when the caller supplied `accepted` or `refused`. Explicit `load-error` is also accepted. Checker evidence is an instruction or summary record, or verify-b's nonempty kernel-log size (including pre-analysis checker refusals). Missing/unreadable logs remain input errors. Lookup and claim reuse only accepted/refused observations. An error-only key is unverified and may be reserved; recording a load error releases its claim. Genuine conflicting checker verdicts still raise an error.

The initial audit inspected 5,071 indexed logs. A concurrent append preceded migration; the locked migration snapshot and final audit each contain 5,072 rows. Three observations were reclassified, preserving every other field and every original log. The index inode stayed stable under its exclusive lock. The full pre-migration backup is `/workspaces/kprog-raw/vindexerr1/index-before.tsv.gz`; exact before/after rows and their evidence are in `corrections.json`.

| Task | Request | Observation | Classification |
|---|---|---|---|
| aframe76 | post-TNNfTY | load-restored, batch001 | Artifact path could not be opened; load-error |
| aframe50 | post-TNNfTY | batch-001 | Source-proof subprogram section contains several functions; load-error |
| aframe50 | post-TNNfTY | batch-002 | Static helper section outside the loader's accepted layout; load-error |

Index observation counts changed from accepted 1,492 / refused 3,580 / load-error 0 to accepted 1,492 / refused 3,577 / load-error 3. These are observation rows, not application/request totals. Both aframe50 keys now miss lookup because they have no checker verdict. The aframe76 key returns the refusal in `load-restored-actual` (batch002), with the startup record excluded from matching loads. All 3,547 keys with actual checker verdicts retain their verdicts.

Validation: `python3 kprog/results/verify-tasks/vindexerr1/check.py` passes 19 isolated checks, covering error-only lookup/reservation, busy claims, retry after a launch error, subsequent checker verdict reuse, accepted verdicts, early checker output, explicit errors, real conflicts and missing logs. Final read-only lookup checks cover all three corrected keys. A scan of all 5,072 current logs identifies exactly these three load errors. `audit-summary.json`, `summary.json`, `corrections.json` and `check.log` retain the results. No generator, checker, launcher, kernel or application source changed. This follows design.md's requirement that B be checked by the stock verifier.

Next step: none for this tooling task. The coordinator can continue verification using the corrected index. No background jobs remain. Blockers: none.
