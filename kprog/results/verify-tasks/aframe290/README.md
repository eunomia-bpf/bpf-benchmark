# aframe290: fresh outlined-helper generation and first-load handoff

Request post-HZ4h1r generated successfully from clean candidate 38f8b236353a925dd9a0f823be41e299a3bb913b in 1200.8 seconds. Source commit and content identities match at generation start and end. The caller frame is 472 bytes and the helper frame is 16 bytes; rounding each frame to 32 bytes gives a 512-byte call chain. Every BTF FUNC references a FUNC_PROTO and the outlined helper has four parameters. The optional live-interval diagnostic exited 134; its log is retained separately from the successful generation and frame measurement.

bsame.py reports different bytecode from the retained aframe286 artifact. The shared verdict index reserved the first load at 2026-12-07T06:50:26Z under task aframe288, key 03e3409dc19807b8bd55b867b5455da73b6ac9a55d58f646c34324f33edecf36. No second claim was made. Preparation submitted relay aframe288-001 for the existing 16 GiB guest driver, using the current Workspace address 10.42.1.20. The generation memory limit does not apply to the guest.

The production candidates remain in /var/tmp/kprog-worktrees/kprog-aframe288 at 38f8b236353a925dd9a0f823be41e299a3bb913b; the 30 commit ids are in candidate-commits.txt. No production landing or new checker verdict is recorded here yet. Prior verdicts remain attached to their artifacts.

Counts before -> after, carried forward without a census: bcc 23/23 -> 23/23; cilium 28/28 -> 28/28; katran 1/1 -> 1/1; otel 6/13 -> 6/13; tetragon 66/115 -> 66/115; Tracee 140/169 -> 140/169; arm64 264/349 -> 264/349; post-HZ4h1r 0/1 -> 0/1.
