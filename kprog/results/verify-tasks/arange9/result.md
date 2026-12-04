# Next step

Finish the active generation batches in /workspaces/kprog-raw/arange7/generate-rest0.sh, generate-rest1.sh and generate-rest2.sh. Supervisors: 3563825, 3588151 and 3588152; generator PIDs: 3563828, 3588154 and 3588155. They use /var/tmp/kprog-worktrees/kprog-arange7, which must stay available while they run. Expected finish approximately 2026-12-04 06:30 UTC, an estimate affected by shared CPU use. The worktree TTL reaches about 07:50 UTC.

Run python3 /workspaces/kprog-raw/arange7/pack2.py after new outputs appear. It compares B with bsame.py and consults/claims the verdict index, preserving canonical-same verdicts. Only a newly claimed different B may be loaded once. The existing spark1 driver2 has completed batch-002 and powered its guest off; new loads need a resumed driver with the stale finish marker handled. The archives and two completed claims have already been imported and released.

The next compiler step is frame allocation for the map-lookup expansion: start from candidate.patch, frame-source-windows.txt, logs/*post-7Jk1zZ.log.gz and logs/*post-JJoagQ.log.gz, and kprog/verifier_shaping.py:reuse_frame_storage/frame_allocation. Candidate generation files record exact B and their flags. Pass-2 bounds are carried through the original guarded indexed read; private stack stores below -512 prevent acceptance. Keep the two existing Tracee acceptances. With no gain, retain the candidate patch and drop arange7 after its jobs finish.

A lightweight MIR capture process is running under /workspaces/kprog-raw/arange8/capture-mir.py; its PID is in capture-mir.pid. It copies a completed compiler intermediate into /var/tmp/kprog-tmp/arange9-source/frame.before.mir for frame diagnosis. It performs no generation or load.
