xframe183: candidate committed; generation running, no new verdict.

Unlanded commits:
3bce217126 Preserve zero-extended ALU32 values in private spill webs (restored).
901d8c235a Release completed scalar layout analysis tables before demand propagation (restored).
c03109b5e3 Remove unread private spill components before frame placement.
Nine lifetime tests passed; addresses, observable stores and partial reads kept.

Retained B frame: 440 -> 840 B, directly accessed bytes 436 -> 836;
59 -> 105 offsets; entry zero stores 1 -> 20. B1 at -824 remains the earlier
refusal at 4fac9fcf36. Different compiler baselines prevent attributing all
400 added bytes to d85a0b9e57. Original MIR object IDs are unavailable.

Counts before -> after (supplied snapshot, no census):
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.

Running pipeline 1400187, generation 1400189; expected finish ~11:42Z.
Outputs /workspaces/kprog-raw/xframe183/{generation.exit,gen/,load.exit,load.json,candidate-layout.json,live/}.
Worktree /var/tmp/kprog-worktrees/kprog-xframe183; TTL 2026-12-07T12:55:38.492019+00:00.

Exact next step: inspect the completed generation/frame report and load.json;
the driver compares retained xframe181 B, records frames >512 B unloaded,
and otherwise claims/loads a changed B once outside the generation limit.
Use frame headers and placement reports in live/ to identify remaining objects.
Land on named gain; otherwise save/drop after recording the measured cause.
Blocker: generation and candidate verdict pending. Zero loads this session.
Receipt: kprog/results/verify-tasks/xframe183/README.md.
