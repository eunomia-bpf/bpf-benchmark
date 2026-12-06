Arm64 landed-source sweep aframe161

Snapshot 2026-12-06T09:00:43.475444+00:00. Source pinned to landed master ea65d4d6d7d2b587cfc515ad8551a492fa4c6019; verification source c65d03ba6587a59916d4e33853e8757c12664b10. Production changes: none. Cohort: 66 newest indexed refusals without any retained acceptance (48 Tetragon, 18 Tracee). Twenty-four newer refusals with an earlier indexed acceptance and twenty-six additional retained acceptances from receipts/census are excluded. All 259 retained accepted requests have zero generation and zero load in this sweep. The 349-request census combines retained index, task receipts and the recorded census. counts.tsv gives accepted / total before and after per application; pending and generation errors remain in the denominator.

Before accepted / total: 259/349; snapshot after: 260/349. Cohort states: {'refused': 41, 'accepted': 1, 'generation-incomplete': 24, 'pending-generation': 0}. Actual new loads: 22. Every different B uses the retained inputs and vindex claim (0 retained, 1 reserved for one first load, 3 busy). Equivalent B stops before a load. Twenty-seven retained object paths were already absent at setup; for these, bsame.py --digest compares the regenerated executable digest with the retained indexed B_digest. Each B retains its own verdict and generation commit. Actual-load summaries are saved beside guest logs using vlog.py. Raw evidence remains under /workspaces/kprog-raw/aframe161.

Two generation workers use CPUs 8-19 and a 6 GiB per-process virtual memory limit. Generation has a 7200-second timeout. Guest loads have 16 GiB and one concurrent checker process per guest, across two Sparks. Transfer manifests and result identities record source, checker, executable and kernel hashes. Each guest writes a fresh output directory. Task scripts and durable process metadata are retained here.

Worktree: removed after generation and packaging. Background PIDs at launch: {'cleanup-guard': '656334', 'driver': '655966', 'server': '655965', 'generate': '653115'}. Expected generation end: 2026-12-06T09:00:12.183490+00:00; lifecycle guard deadline 2026-12-06T09:10:12.183490+00:00. Spark load duration depends on the changed programs. Generation and checker logs stay on the PVC or Spark and transfer back on completion.

Exact next step: Read programs.tsv and vlog summaries; assign remaining refused requests by their recorded instruction evidence. Busy claims stay with their owning tasks; generation-incomplete entries need continuation from generate.log.

Blockers: none recorded in this snapshot.
