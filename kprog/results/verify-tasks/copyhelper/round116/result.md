Copy/fill byte-copy dispatch, round 116

Candidate source ffc1b6627c9f1de3cf55998bc6481b833046acf1 includes production 6d07f2cd7e (shared map-value dispatch across ordered byte copies) and test ffc1b6627c (395 recognition and semantics cases passed in round115). The existing observed-width spill changes remain in its saved chain. No production change landed in this round.

The predecessor pipeline stopped before any claim or load: its request-file path selected the loads directory rather than the raw-output directory. This round corrected only the persistent orchestration driver and continued from the completed first generation. Both objects were generated from clean candidate source; the second generation completed successfully. Both differ from their round114 objects according to bsame.py, and both retain a 504-byte object frame.

post-fg2gAp: reserved, loaded once, refused at B43637 after 16,777,217 processed instructions (processing limit). BTF source record B43596 maps the refusal to generated line3851: the 64-bit ordered store at P0x1346, following the P0x1342 load inside the P0x1340 qword-copy iterator. instruction-context.json records the source lines and decoded P instructions. The earlier round114 refusal at B79128/P0x42fe remains recorded with its earlier B.

post-vGBOlO: retained indexed refusal, zero loads. Shared key d346bc6de15f41528cb2830a0ec93bdcb91892699e5dc279edf9da93af998a87. Its object differs from round114 and matches this round's indexed B and context. No claim or load was repeated. No state capture was run.

Generation and launch source: ffc1b6627c9f1de3cf55998bc6481b833046acf1. The launcher invokes the shared guest verifier at 8dc165c354c3c3a71b23e481a0a7d7acfe16aba7; run_guest.sh, verify_guest.py and inner_shapes.py have identical content in that source and the candidate (source-identities.json).

Retained counts before -> after (no census refresh):
- Named x86 Tetragon: 0/2 -> 0/2.
- Copy/fill cohort: 33/43 -> 33/43.
- x86 Tracee: 7/8 -> 7/8.
- arm64 Tracee: 26/31 -> 26/31.
- Named arm64 Tetragon: 0/2 -> 0/2.

The candidate worktree was saved and dropped at 2026-12-06T06:18:49Z, before its 07:05Z deadline. Patches and commits are preserved in /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper111-20261206T061849Z/. Compiler scratch for rounds115/116 was removed; cleanup.json records it. All objects, logs and verdict evidence remain on persistent storage; candidate-evidence.tar.gz also retains both objects and load evidence. Pipeline PID597274 completed with exit0; no job remains running.

Exact next step: restore the saved candidate chain in a new wt.sh task worktree. Inspect and fold the repeated memory-domain dispatch for the ordered 64-bit pair P0x1342/P0x1346 inside the qword iterator, preserving widths, register effects, access order and fallback semantics. Generate only these two still-refused requests, compare with round116 using bsame.py, and claim/load each different B at most once. The current first refusal provides the instruction target; the next candidate requires its own verdict.

Blocker: neither named request gained an acceptance; the measured refusal is the processing limit at the qword-store lowering. The assigned candidate-verdict step is complete.
