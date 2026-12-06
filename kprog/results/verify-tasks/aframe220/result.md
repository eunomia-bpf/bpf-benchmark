Unlanded candidates:
2d28bb62a3 Outline a native region before arm64 aggregate promotion
923d3b38a7 Preserve shared completion exits when outlining native regions
bbce3898ea Report native-region extraction eligibility evidence
593df94020 Remove unreachable frontend continuations before region extraction
85c8fbe36b Include the LLVM unreachable-block utility declaration
b69f6b4f28 Resolve native labels after unreachable-block cleanup
df8ec3f55c Bound arm64 optimizer units with automatic native-region extraction
24a5c79a96 Choose eligible native boundaries before outlining optimizer regions
Counts before -> after: bcc 23/23 -> 23/23; cilium 28/28 -> 28/28; katran 1/1 -> 1/1; otel 6/13 -> 6/13; tetragon 66/115 -> 66/115; tracee 139/169 -> 139/169; total 263/349 -> 263/349.
908443 instructions: O2 583872 KiB / 70.427 s; 2220489: O2 2984896 KiB / 339.142 s, one run each.
Final SSA and automatic/folding fixtures each agree on 65536 O0/O2 cases; BPF fixture rounded frames 64 B and one helper.
Full post-5VMIVk generation at df8ec3f55c: error after 124.8 s; selected region ineligible, caller 7109225 instructions. Zero B, comparisons, claims, loads or new verdicts.
24a5c79a96 adds candidate eligibility and partial IR retention. Detached retained-IR pipeline PID 67518 is running; estimated finish 16:25–16:50Z, unmeasured; logs /workspaces/kprog-raw/aframe220. Generation PID 62779 ended.
Worktree saved to /workspaces/kprog-raw/worktrees-saved/kprog-aframe220-20261206T161918Z and removed.
Exact next step: Read /workspaces/kprog-raw/aframe220/{automatic-selection,bounded-O2,fold,final-inline}.json and bounded-pipeline.rc once; do not repeat either measured piece optimizer or the completed full frontend. The detached pipeline reads /var/tmp/kprog-tmp/aframe217/split-two.bc and writes /var/tmp/kprog-tmp/aframe220/automatic-large{,-O2,-fold,-final}.bc; a selection stop retains automatic-large.bc.partial. If selection stops, use the last native entry/exit and caller/helper instruction counts in automatic-selection.log to repair that boundary. If the final module exists, restore the eight saved candidate commits through 24a5c79a96 in a fresh wt.sh worktree, check all bounded function sizes and final helper layout, and resume backend/BTF generation from that retained module with the unchanged native request. Measure actual rounded frames and canonical BTF before guest loading. Generate only remaining eligible named requests from /workspaces/kprog-raw/aframe207/requests.tsv after rechecking retained acceptances, locate the two historical refused comparison IDs in earlier records, compare retained objects with bsame.py, claim changed B with vindex, load only reserved keys once in a 16 GiB arm64 guest outside generation limits, add verdicts and land only on named gains. The prescribed two comparison IDs remain unresolved in the supplied aframe217 receipt.

Receipt f8ce7cdaa4b6bf218a471f3fe44e135aab8cddcc records the measurements and full-generation failure. At 2026-12-06T16:21:18.494472+00:00, the corrected retained-IR selector has progressed through native boundaries; selection-progress.json preserves the last caller/helper instruction counts. Detached pipeline PID 67518 remains the continuation job; use its phase JSON for completion.
