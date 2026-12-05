# Tracee arm64 copy-result stack lifetime

Named cohort: post-r9Lp3W. Before: 0 accepted / 1 refused. After retained verdicts: 0 accepted / 1 refused. This continuation adds zero checker verdicts. Application-wide totals remain with the coordinator census.

The inherited candidate 4cd282178ddfed3d06faae21f2ede70042de813b generated successfully. Its rounded frame chain is 544 bytes: entry depth 472 rounded to 480, helper depth 64 rounded to 64. bsame reports different executable material relative to atrframe6/gen-final. No claim or load was made for this over-limit candidate. Full frame evidence and the comparison are in /workspaces/kprog-raw/atrframe7/{frames-candidate.json,arm-records.json,frame-instructions.json}.

Candidate 9900fbe2576df5ede06592a5a6b4a7db019dceb2 computes the same packed copy-result fields at the terminal iteration, before numeric-iterator cleanup. Both copy call sites consume the helper return value; removing their unused output-slot store shortens the output pointer lifetime. The probe-read route still writes its output slot. All byte reads, destination stores, native recovered-read choices and result reconstruction keep their existing paths. Design: the faithful ISA interpreter preserves target semantics.

This commit changes one production file, +9/-13. The inherited candidate series including this change totals production +11/-9 in arm64_sim_local_bpf.h and VerifierLoopShaping.h, and freeze evidence +2. No repository test-source lines were added. The raw arithmetic comparison covers all limits 0..4095, eight mode combinations, all zero-byte terminal positions and nonzero terminal byte samples 1 and 255: 67,190,768 terminal-result and empty-loop comparisons passed. git diff --check passed. Call-site review found two copy callers using the returned value and one probe-read call using the output slot.

Generation at 9900fbe257 is running. Stack reduction and checker acceptance have no result yet. Production candidates remain in the detached atrframe6 task worktree and have not landed.
