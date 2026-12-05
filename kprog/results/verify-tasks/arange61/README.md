# Arm64 copy-tail candidate results

Candidate d41aeaec9291424f41b89e27e6cdf6ece281617c generated different B for post-3JT6pR and post-7d0EC6 according to the retained executable comparison. Each B has a 424-byte main frame and a 480-byte rounded call-chain frame. Both received one first load on the arm64 Spark guest path, using verification source c65d03ba6587a59916d4e33853e8757c12664b10. Archive identities were checked and both verdicts were durably indexed under arange60.

| Application | Named cohort before | Named cohort after |
| --- | --- | --- |
| Tetragon | 0/15 accepted | 0/15 accepted |
| Tracee | 0/6 accepted | 0/6 accepted |

Both B at d41aeaec92 were refused after 16,777,217 processed instructions, against a 16,777,216 limit, at B12049. The final instruction is `r1 = *(u64 *)(r9 +0)` with preceding byte stores into the 496-byte stack map at offsets 60, 61 and 62. The first log records max_states_per_insn=27, total_states=513738 and peak_states=714907. These observations locate the processing-limit termination; they do not establish which earlier branch caused the accumulated states. The earlier B at 119f42d918 keeps its refusal at B12552 after 4,561,551 processed instructions.

The workspace container restarted during access recovery and removed the temporary worktree. The persistent commit, generated B and comparisons survived. The scheduling script had stopped at a same-file copy before any claim/load. This session removed that copy, packaged the pinned verification source from git, reserved both new artifacts, updated the transfer address and resumed the existing two Spark workers. Collection completed with one load per B. The transfer server was stopped. The missing arange60 worktree registration was dropped with wt.sh; its complete candidate patch is retained at /workspaces/kprog-raw/arange61/d41aeaec92.patch.

No production change landed. No remaining-cohort generation was started. The candidate remains saved for the next correction. Raw evidence is /workspaces/kprog-raw/arange61/ and the guest logs remain under /workspaces/kprog-raw/arange60/results/.
