# Generation exit status

Production commit `c6db3ef927` reports generation status counts and returns 1 when any request ends with status error. Per-request gen.json, artifacts and logs remain in their existing layout. The grouped vfscalar23 driver reports request counts and the same exit status. Nineteen sequential shell callers explicitly handle generation exit 1 before loading completed requests, across 34 call sites. Other nonzero exit codes propagate. Generation-only launchers retain the generator's exit status.

| Check | Before | After |
|---|---|---|
| Cilium post-97zM9Z, missing-native-input error control | status error; exit 0 | status error; exit 1; error=1, generated=0 |
| Cilium post-97zM9Z, original native input | status generated; exit 0 | status generated; exit 0; error=0, generated=1 |
| Grouped driver, two identical cached error requests | exit 0 by source inspection | exit 1; error=2, generated=0 |
| Grouped driver, two identical cached generated requests | exit 0 by source inspection | exit 0; error=0, generated=2 |

Each real generation check used one request from the x86 baseline. The error control substitutes a missing input path in its own request row. Both original generation attempts and their records remain under `before/`. The new checks use separate output directories. The grouped-driver checks consume copies of those retained records and generate no additional B. The shell checks exercise every changed call site's continuation with exit 0 and exit 1 and propagation with exit 2. Python and shell syntax checks passed.

The one named Cilium program remains 1/1 accepted before and 1/1 accepted after. The tool fidelity control loads its recorded original B once, accepted with 4 processed instructions and stack depth 8. The newly generated B loads once, accepted with 3 processed instructions and stack depth 0. There is no refusal instruction. Both summaries were obtained with vlog.py. Each load used one 3 GiB guest with two vCPUs on lab CPUs 18-19. The baseline accepted verdict comes from `kprog/results/verify-baseline-20261202/verdicts.tsv`. Other applications were not sampled; application-wide and all-program counts remain the coordinator census's responsibility.

The loads used the stock checker through kprog/verify. The tested generator source starts at `36814bb768` plus the production patch; the final generator and grouped driver are recorded in verification-tool commit `c6db3ef927`. verify_guest.py, verify_b.cpp and run_guest.sh are unchanged between those commits. Per-request source identity and artifact records are retained in `gen-clean/` and `gen-error/`; `landed-source.sha256` records final source digests.

Caller audit: run_guest.sh and run_guest_arm64.sh invoke loaders independently of generation exit status; verify_guest.py selects only status generated records. groups.py reports generation errors as B-generation-failed. The active arm64 census's `/workspaces/kprog-raw/acensus2/generate-2.sh` records the exit code, while schedule-v2.py selects generated requests without depending on a zero exit code. Archived coordinator-local scripts outside the repository include set-e generation/verification chains; before reusing those historical scripts, apply the explicit exit-1 handling shown in the landed sequential callers. Existing processes and their scripts were preserved. Other Python drivers importing gen.py use its unchanged one()/one_unlocked() API.

## Next step

The genrc task is complete. Future generation runs use the landed generator. Census reports should retain B-generation-failed rows separately from checker verdicts. Before reusing a coordinator-local historical chained script, handle generation exit 1 and continue loading completed requests, as in `kprog/results/verify-fix-20261202/vfscalar4/run.sh`. Start from this receipt, `/workspaces/kprog-raw/genrc/callers.txt`, and `tracked-shell-callers.txt`. There is no blocker for the landed fix.

Raw output is `/workspaces/kprog-raw/genrc/`. `records.tar.gz` retains the request rows, before/after generation records and logs, verifier records and summaries, source identities, caller inventory, and validation scripts/output. Compiler scratch contains build products only.
