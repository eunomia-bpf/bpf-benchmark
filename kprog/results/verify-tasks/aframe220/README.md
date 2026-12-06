# Automatic native-region optimizer units

Snapshot 2026-12-06T16:20:19.858563+00:00. No production change landed. The task worktree was saved to /workspaces/kprog-raw/worktrees-saved/kprog-aframe220-20261206T161918Z and removed. Saved candidate commits, in order:

```
2d28bb62a3 Outline a native region before arm64 aggregate promotion
923d3b38a7 Preserve shared completion exits when outlining native regions
bbce3898ea Report native-region extraction eligibility evidence
593df94020 Remove unreachable frontend continuations before region extraction
85c8fbe36b Include the LLVM unreachable-block utility declaration
b69f6b4f28 Resolve native labels after unreachable-block cleanup
df8ec3f55c Bound arm64 optimizer units with automatic native-region extraction
24a5c79a96 Choose eligible native boundaries before outlining optimizer regions
```

The retained 908443-instruction helper completed O2 in 70.427 seconds at 583872 KiB peak RSS. The retained 2220489-instruction helper completed O2 in 339.142 seconds at 2984896 KiB peak RSS. Each piece size was optimized once; the first measurement launcher lacked /usr/bin/time and stopped before an optimizer ran. The candidate chooses a 900000-instruction limit and a 450000-instruction region allowance for capture growth. These are piece measurements; the complete partitioned module's optimizer peak remains to be measured.

The candidate integrates automatic selection into the arm64 generator. It forms native-label single-entry regions, retains noinline helpers during O2, checks every pre-optimization function against the limit and folds temporary helpers afterward to retain at most one region helper. The design sentence is kprog/docs/design.md: 把目标程序切成更小的、对 verifier 可处理的 region,并在它们之间 emit 边界 materialization。

The original SSA-output fixture stopped in LLVM aggregate extraction. An intermediate mixed aggregate/scalar workaround completed extraction with unequal checksums; ssa-output-agreement.json retains that result. The final implementation uses ordinary extraction followed by explicit capture packing. fixtures.json and fixtures2.json each record agreement on 65536 inputs at O0 and O2 for SSA outputs and automatic selection/folding. Automatic fixture function sizes are 63, 38, 44, 42, 46, 50, 34, 34 and 47 instructions. Its final layout has one helper. The BPF fixture has caller frame 40 bytes, helper frame 0 bytes and combined rounded frames 64 bytes. These fixtures have no checker load.

The single full post-5VMIVk generation at df8ec3f55c completed its frontend and ended with status error after 124.8 seconds: automatic selection returned 6 for trusted_arm64_arm64_sim_xdp with 7109225 LLVM instructions. It produced no B. gen.json, cache.json and generation.log retain the command evidence. 24a5c79a96 checks actual outside predecessor edges and extractor eligibility during selection, logs native boundaries and retains partial IR on an incomplete partition. The updated focused tests pass. Its retained-IR pipeline is running, PID 67518, with no worktree dependency. Estimated completion 16:25–16:50Z, unmeasured. Raw phase logs are written on the PVC under /workspaces/kprog-raw/aframe220.

Only post-5VMIVk was attempted from the named 20; no accepted request was regenerated. There are zero bsame comparisons, claims, guest loads or new verdicts. No verification-tool change or new load commit applies. The 20 named requests still lack a newly produced B at this snapshot. The inherited application counts, without a new census, are bcc 23/23 -> 23/23; cilium 28/28 -> 28/28; katran 1/1 -> 1/1; otel 6/13 -> 6/13; tetragon 66/115 -> 66/115; tracee 139/169 -> 139/169; total 263/349 -> 263/349.

Exact next step: Read /workspaces/kprog-raw/aframe220/{automatic-selection,bounded-O2,fold,final-inline}.json and bounded-pipeline.rc once; do not repeat either measured piece optimizer or the completed full frontend. The detached pipeline reads /var/tmp/kprog-tmp/aframe217/split-two.bc and writes /var/tmp/kprog-tmp/aframe220/automatic-large{,-O2,-fold,-final}.bc; a selection stop retains automatic-large.bc.partial. If selection stops, use the last native entry/exit and caller/helper instruction counts in automatic-selection.log to repair that boundary. If the final module exists, restore the eight saved candidate commits through 24a5c79a96 in a fresh wt.sh worktree, check all bounded function sizes and final helper layout, and resume backend/BTF generation from that retained module with the unchanged native request. Measure actual rounded frames and canonical BTF before guest loading. Generate only remaining eligible named requests from /workspaces/kprog-raw/aframe207/requests.tsv after rechecking retained acceptances, locate the two historical refused comparison IDs in earlier records, compare retained objects with bsame.py, claim changed B with vindex, load only reserved keys once in a 16 GiB arm64 guest outside generation limits, add verdicts and land only on named gains. The prescribed two comparison IDs remain unresolved in the supplied aframe217 receipt.

Receipt f8ce7cdaa4b6bf218a471f3fe44e135aab8cddcc records the measurements and full-generation failure. At 2026-12-06T16:21:18.494472+00:00, the corrected retained-IR selector has progressed through native boundaries; selection-progress.json preserves the last caller/helper instruction counts. Detached pipeline PID 67518 remains the continuation job; use its phase JSON for completion.
