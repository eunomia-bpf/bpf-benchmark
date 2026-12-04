# Continuation

Status: implemented a prefix-preserving fixed-iterator candidate, passed 37,986 semantic cases, generated three B, and completed/indexed two x86 first loads. Candidate 5b5e1ac7e0 is committed and unlanded. No named-request gain is established. The compiler-correctness task remains incomplete.

Exact next step: inspect /workspaces/kprog-raw/copyhelper6/round11/load-arm64.log, arm64-guest.log, comparisons.json and verdicts-arm64/. The existing first-load driver owns the reserved arm64 post-tOqwks claim and automatically adds its result. Do not launch another load for that B/context.

Pending driver PID 3769075; QEMU PID 3769085. The driver began at approximately 07:14:48 UTC on 2026-12-04. Estimated completion 07:45 UTC depends on guest progress; no completion time is guaranteed. Generation PID 3765069 and x86 driver PID 3769500 have completed. No generation work remains.

Continue in /var/tmp/kprog-worktrees/kprog-copyhelper11 while it exists (three-hour TTL). The candidate is also retained as candidate.patch and candidate-source.json in this receipt and raw directory. If the arm64 candidate gains, finish the named-cohort generation/comparisons and first loads needed for landing. If it also reaches the processing limit, preserve the verdict, drop copyhelper11 with wt.sh and investigate caller-state convergence at the copy exit, starting with kprog/formal/c/VerifierLoopShaping.h and append_bounded_copy in kprog/verifier_shaping.py. The prior round10 source-chain trace remains sufficient; the fixed iterator alone has not removed the x86 limit.

Blocker at this snapshot: the arm64 guest has not produced a result file; the x86 difficult request remains refused at the processing limit. This supplies no genuine semantic reason to reject P.
