# Copy/fill preserved-value reconstruction

Base cbd4892964; candidate 97479ebf4b restored as 77b153358a. Production landings: zero. Saved worktree: /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper60-20261205T134838Z. Reconstruction and allocation diagnostics completed; production integration and four acceptance gains remain unfinished.

Both Tetragon requests prove at B21525 that r8 belongs to {slot345,slot347}: 67 backward states each, three equal frontiers (B21471/B21468/B21460), zero unresolved entry paths. Checking r4=slot347 before the selector alone misses later slot347 writes.

Let a/b be raw operands and A/B their addresses adjusted by tag and base with 64-bit wrapping addition. The selector chooses a when unsigned A<B, otherwise b. When B is nonzero B21471 writes the selected raw value to slot347. When B is zero A<B is impossible, r8=b, and B21465 writes a to slot347. Reconstruct r8 as b if B is zero, otherwise slot347. Here b=slot345, its original tag=slot356, and base=slot342. Tag definitions reaching B21457 are slot356 loads at B21452/B7797. Slots345/342/356 have zero stores between comparison and save. Slots345/347/342/356/357 have zero stores between save and both restores B22480/B48730. Slot352 has ten stores in each corridor and is not used.

rematerialize.py removes slot341 and reconstructs both restores, preserving r1/r2 as zero at the original continuation. The first MIR attempt ended with status 134: eight register-liveness, two successor, two terminator-placement diagnostics. Complete log: /workspaces/kprog-raw/copyhelper60/lower.log and lower.log.gz. The corrected variant uses ten normal machine blocks and explicit live-ins. Both requests pass machine checks and reduce the main frame from 528 B to 520 B. Successful diagnostics stop after frame layout, emit no executable B, and perform zero bsame comparisons, claims or checker loads.

The next trial rematerializes slot362's first value at B21696 as stack-arena address plus 296 instead of its B21528 save. Existing narrowing narrows slot362, reuse merges zero cells, and the frame remains 520 B. Keep the slot341 reduction as the continuation candidate; keep the slot362 trial as a diagnostic with zero further peak reduction.

| Request | Retained main/helper | New allocation diagnostic | Remaining frame cause |
| --- | --- | --- | --- |
| x86 Tracee post-3EJcuD | 520 B, one function | none | slot617: 736 accesses/640 stores; slot616: 460/211 |
| x86 Tetragon post-fg2gAp | 528 B, one function | 520 B | another 8 B needed for a single fitting frame |
| x86 Tetragon post-vGBOlO | 528 B, one function | 520 B | same remaining peak problem |
| arm64 Tracee post-rLjXt6 | 536/40 B | none | slot345: 26 accesses/11 stores; slots343/342/341: 155/91/126 accesses |

Retained frame/interference evidence remains in round58/frame-evidence.json.gz and round59. The new measurements are allocation diagnostics, not acceptances. The 520 B x86 frame rounds to 544 B; the arm64 rounded chain remains 608 B. Accepted requests had zero generation/reload.

Inherited counts before -> after: copy/fill 33/43 -> 33/43; x86 Tracee 7/8 -> 7/8; x86 Tetragon 0/2 -> 0/2; arm64 Tracee 26/31 -> 26/31; arm64 Tetragon 0/2 -> 0/2. No new census.

Exact next step: restore 97479ebf4b in a fresh task worktree. Start with this receipt's rematerialize.py and membership.py, plus raw/membership.json, raw/selector-sources.json and raw/frames.json. Generalize the measured selector reconstruction into verifier_shaping.py with the recorded CFG/tag/preservation preconditions; these diagnostic scripts use cohort-specific block/slot IDs and are not a production pass. Next inspect slot360: B21525 saves r5; its nearest non-copy definition is B21519 index3, r5=r5+r1. Its remaining stores/live sets are in round59/slot-trace.json.gz. Removing slot362's first constant spill did not lower the next peak. Then finish Tracee/arm64 source-value reconstruction. Once chains fit, generate from the source worktree, compare bsame, claim/load each changed B once, and land gains.

Raw prefix: /workspaces/kprog-raw/copyhelper60/ (raw/ above). Rebuildable MIR: /var/tmp/kprog-tmp/copyhelper60/. lower2.rc/lower3.rc/lower4.rc are zero; all three frame results are [520]. All jobs finished. No pending generation, guest, claim or load remains.
