Arm64 generation memory measurements, aframe171

Source: 465f9495fad3d0695068ef58c4e1bc99cd1cd365. The worktree restored by the first start remains the task checkout. Raw records: /workspaces/kprog-raw/aframe171/. This step covers 21 allocation-error requests: 14 Tracee and seven OTel.

| Request and phase | Peak RSS, KiB | Address-space limit, KiB | Exit |
| --- | ---: | ---: | ---: |
| post-5VMIVk original C frontend | 7231080 | 12582912 | 0 |
| post-Lm0pa5 original C frontend | 5532420 | 12582912 | 0 |
| post-Lm0pa5 separate preprocessing | 540356 | 6291456 | 0 |
| post-Lm0pa5 preprocessed frontend | 4812612 | 6291456 | 0 |

post-Lm0pa5 has 6617 generated instruction labels. Its unoptimized bitcode is 160447132 bytes and contains 636053 alloca, 1457472 branch, 1524579 load and 980334 store records. instruction-evidence.json records these measurements. The frontend allocates both the expanded simulator and its unoptimized LLVM IR. Separate preprocessing was measured as a compiler experiment; production source has not changed.

The initial 10:04 launches stopped at the full filesystem. A completed original frontend peak remains in frontend-clang-25644.time. The interrupted O2 record is empty; measure2.sh starts the unfinished O2 case and retains its own records. The preprocessing experiment has separate command and resource logs. No B was claimed or loaded in this step.

The shared object store contains an empty loose object 93296a68e5781fda22fde813d6e5ef1d1127f1e0. Reading a full HEAD commit stat fails on that object; path-scoped diff remains available. Raw measurements and source files remain intact.

Counts carry forward the aframe168 349-manifest snapshot. Concurrent tasks keep their own receipts.

| Application | Before accepted/manifest | After accepted/manifest |
| --- | ---: | ---: |
| bcc | 23/23 | 23/23 |
| cilium | 27/28 | 27/28 |
| katran | 1/1 | 1/1 |
| otel | 6/13 | 6/13 |
| tetragon | 66/115 | 66/115 |
| tracee | 137/169 | 137/169 |
| All | 260/349 | 260/349 |

Next step: finish the post-Lm0pa5 O2 memory record and the post-5VMIVk preprocessed-frontend experiment, then select the phase-local allocation reduction. A candidate must generate the named cohort inside 6291456 KiB, compare B with bsame.py, obtain first verdicts under vindex claims, and land when named requests gain. Retained verdicts stay with their original B.
