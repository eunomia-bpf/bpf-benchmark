# arm64 Tracee capture continuation

Observed 2026-12-05T13:57:14.918327+00:00. The ajump3 capture supervisor PID 850000 and QEMU PID 850003 are still running. Live process state differs from this task's premise that they had ended. Both capture.log and guest.log have zero bytes. diagnostic/ is empty; full-state.log, guest.rc, histogram.json, source-map.json and analysis.done are absent. QEMU has approximately one CPU of accumulated utilization; this does not establish guest boot progress. Evidence: /workspaces/kprog-raw/ajump4/process-state.json.

The existing capture started at 2026-12-05T12:39:13Z. Its earlier 13:25Z estimated completion has passed; no reliable replacement finish time is available from these observations. The capture runs outside the generation memory limit. This session preserves both processes, starts no duplicate capture, and ends at the shared no-wait boundary.

At candidate 3fbe795c09554fafc72df053ae6f321824a14d81, post-djjiwy retains refusal at B5875 after 5,437,260 processed instructions; post-zxoS6w retains refusal at B4384 after 5,106,531 processed instructions. Each records a sequence of 65,537 jumps. These are the retained ajump2/ajump3 records, not new measurements. Verification-tool commit: 9c269730590292e6bc3f66c4c5aac99fd5ce37cf.

Tracee named requests accepted/refused before 0/2 and 2/2, after 0/2 and 2/2. The inherited thirteen-request cohort retains accepted 8/13 and refused 5/13. Application totals remain with the coordinator census. Other applications have zero generation and zero loads this session. This session has zero production changes, B regenerations, bsame comparisons, new verdict loads or index updates. No instruction histogram or measured lowering cause is claimed.

The ajump2 worktree remains at the candidate commit with zero tracked changes. It was neither landed nor dropped; its recorded TTL ends 2026-12-05T14:44:05.970796Z. The retained candidate patch is /workspaces/kprog-raw/ajump2/candidate.patch. The capture uses retained objects under /workspaces/kprog-raw/ajump2/, so its inputs are independent of worktree cleanup.

The blocker is completion of the existing capture with instruction evidence. Continue from result.md once diagnostic output exists or the existing process exits.
