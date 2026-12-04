# Register-spill compilation choices

Session snapshot 2026-12-04T00:41:50.309127+00:00, source 5906dd48b07480d61ae8406d205ed9d607b1991f. Production changes: 0. The detailed continuation, running PIDs, estimated finishes and exact next files are in result.md and processes.json.

The committed arm64 receipt is arm64/README.md; the x86 baseline receipt is x86-default/README.md. Measurements and their MIR frame objects are retained in measurements.tsv and compiler-options/. The per-program refusal excerpts accompany each load receipt. post-Gx6qG2 direct-llc trial: refused. See Gx6qG2-vlog.tsv.

| named cohort | retained accepted before | retained accepted after |
| --- | ---: | ---: |
| x86 Tetragon | 1/3 | 1/3 |
| x86 Tracee | 0/2 | 0/2 |
| arm64 Tracee | 1/5 | 1/5 |

The new arm64 trial B have 0 accepted / 5 refused (four first loads and one retained match). The new x86 default B have 0 accepted / 4 refused. Historical acceptances remain attached to their original B. Full-application counts are maintained by the coordinator census.

The source P and stock checker remain unchanged. No timing run occurred.

## Continuation 2026-12-04

The latest state is in result.md. The allocated spill/IR handoff for xframe20 is spill-origins/README.md; the selected x86 first-load results are x86-selected/README.md. Production changes: 0. The post-JnVyYp primary matrix is complete at a minimum of 9224 pre-packing MIR bytes. processes.json records current task PIDs.

## Compiler-option closure

The step is complete; see closeout/README.md and result.md. All 80 primary and 30 supplemental option measurements are recorded. None meets 512 bytes. The final selection queries reuse four x86 refusals, and this session performs zero loads. The unchanged task worktree was dropped after the pending measurements ended. The next work starts from spill-origins/README.md and its per-request value witnesses.
