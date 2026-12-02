# Scalar-push regression continuation

The retained vfscalar21 census records the following accepted programs against the 96-program baseline. Pending entries await their first verdict for the candidate. The running completion job preserves existing verdicts and generates missing B under the per-request generator lock.

| Application | Before accepted | Candidate accepted recorded | Pending verdicts |
|---|---:|---:|---:|
| OTel | 7 | 5 | 0 |
| Tracee | 17 | 14 | 26 |
| Tetragon | 18 | 35 | 0 |
| BCC | 21 | 0 | 25 |
| Cilium | 33 | 0 | 64 |
| Katran | 0 | 0 | 1 |

The known acceptance changes are OTel perf_go_labels and perf_unwind_hotspot. The complete regression list follows the completion job. continue.sh waits for its complete phase, packages and commits that list, then runs the probe-read argument trial. helper-length-window.sh generates and checks the affected OTel program and its application, commits a passing change, releases the window, and records the all-program check.

hotspot-cells.json and hotspot-analysis.md record the read-only frame investigation. readset.patch applies to the current generator and retains auxiliary cells only at possible native read offsets, with all cells retained for an unknown read. After the argument-repair census completes, helper-length-window.sh frame checks this candidate against that census.

Raw continuation output: /workspaces/kprog-raw/verify-fix-scalar22-20261202/continuation.log. Raw argument trial: /workspaces/kprog-raw/verify-fix-scalar22-helper-length-20261202/.
