# arm64 Tracee region storage continuation

aframe266: typed-region candidate restored and checked; generation continues.

Named request: arm64_qemu_corpus_19700101_000002_713901-post-HZ4h1r.
Production changes: unlanded candidate a09787ed3d in /var/tmp/kprog-worktrees/kprog-aframe266. Nothing landed.
Candidate commits, in order:
9a67a6a0b6 Preserve typed register pairs across arm64 copy lowering
4ede8d7042 Materialize arm64 register pairs before reconstruction
5723d9caaf Avoid expanding inert SP release bodies in direct arm64 instructions
5426810de9 Specialize direct arm64 register writes with no SP operands
a08ce60ecf Point arm64 frontend evidence at its retained phase records
0a51539056 Specialize SP-based direct accesses without native writeback
d38fe3a6b9 Emit arm64 frontend IR without optimized-codegen expansion
7627a222ff Integrate typed arm64 region storage sequence
46c30c6aaf Preserve optional region layout and compiler source identity
f4bf5ef9b8 Match the two measured capture repacking stages
4240a5ffa3 Record typed-region frame reduction evidence
a6b41ec21f Accept bounded optional region partition arguments
caae60b23d Compare unchanged optional regions by complete decoded IR
a09787ed3d Retain arm64 writer implementation entry points during region lowering

Restored the seven aframe261 candidates and the saved typed-region storage sequence. Retained bounded O0 frontend emission and corrected optional focused-bound argument parsing. The absent-focus fixture compares every decoded IR line except its input-path comment. Restored writer implementation entry points consumed by specialized direct handlers after combining the header candidates.
Validation: 82 region-transform fixtures across 65536 inputs agree before/after at O0/O2; all 7680 actual-header writer-equivalence cases pass. The initially observed argument parsing, serialized-bitcode comparison and missing implementation macro errors keep their logs. The writer correction has a fresh generation attempt and no bytecode yet.
Earlier 330214eed8 MIR: frame 5696 B; resident objects 5356 B; live virtual-register peak 348 B, nonrematerializable peak 324 B. Witness machine block 3397, IR .preheader1679202, COPY, slot 433632r. Source diagnostic remains generated line 165; initial machine stores are at -5688 and -5472. These are compiler measurements, with zero checker loads.
Current generation candidate and verification source a09787ed3d: preprocessing and O0 frontend completed. Automatic region partitioning is running; observed peak RSS 3097280 KiB. No final frame or checker verdict is claimed. New B objects, bsame comparisons, claims and loads: zero.
Counts before -> after (carried forward, no census refresh): bcc 23/23 -> 23/23; cilium 28/28 -> 28/28; katran 1/1 -> 1/1; otel 6/13 -> 6/13; tetragon 66/115 -> 66/115; Tracee 140/169 -> 140/169; arm64 264/349 -> 264/349; named 0/1 -> 0/1.
Pending PIDs: generation 719088; stage monitor 724711; per-stage frame/live diagnostic driver 725454.
Expected outputs: /workspaces/kprog-raw/aframe266/generation.rc, generated-writers/<request>/gen.json, commands-latest.jsonl, stage-profile.json, measurements.json and measurements.done. Final generation may take several minutes beyond 2026-12-07 00:20 UTC; this is a scheduling estimate, not a completion guarantee. Scratch stage modules are /var/tmp/kprog-tmp/aframe266/snapshots. The corrected generation overwrites generation.rc only on completion; earlier-attempt.rc retains the previous status.
Worktree created 2026-12-07T00:01:47.685744+00:00, three-hour expiry 2026-12-07T03:01:47.685744+00:00; leave the running worktree intact for continuation, then land or save/drop within that limit.
Exact next step: read the existing generation and diagnostic outputs without regenerating. Summarize every completed stage's frame/live logs and inspect the first failing stage if generation stops. Require every rounded call chain <=512 B. When B exists, verify gen.json source identities and compare with the latest retained B using prepared /workspaces/kprog-raw/aframe266/stage.py; it performs bsame and vindex claim. Stop on same, retained (0) or busy (3). Only reserved (1) proceeds to the prepared 16 GiB Spark load driver, server port 20266 and a fresh relay request. Collect and add the verdict, summarize with vlog.py, and land with wt.sh land aframe266 only when the named request gains. For a continued frame or generation failure, retain the measured instruction evidence and save/drop the worktree. No full or performance run is scheduled.
Blocker: final generation and frame measurements pending; no external access blocker.
