aframe131: retained arm64 request diagnostic handoff

Named request: arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY (Tracee).
Tracee named cohort before: 0 accepted / 1 refused; after: 0 accepted / 1 refused.
Other applications: zero generations and loads; application totals remain with the coordinator census.
B at 1a379a3ce081b0a13fb99e560e83b1e1b8ab7971 keeps its indexed refusal: 16,777,217 processed instructions, 440-byte stack, first refusal B14381 / P0x21d0.
This session generated zero B, performed zero ordinary verdict loads, and submitted one logging-only diagnostic capture. Its executable SHA256 is 1205e238077debd5d31d032b98ed66bdc576eae838d8045a30ecb2a1503f7351.

The saved candidate chain restored cleanly in the aframe131 task worktree; whitespace checking passed. No production change was made. The worktree was saved and removed at /workspaces/kprog-raw/worktrees-saved/kprog-aframe131-20261206T012635Z.
All 3,407 generated-source BTF records match the retained rendering, with zero mismatches. Mapping covers B14381 / P0x21d0 and P0x3318/P0x332c; native-source-locations.json retains 5,048 annotation locations for capture analysis without requiring the temporary rendering.

Diagnostic directory on spark1: /home/yunwei37/kprog-verify/aframe131-diagnostic.
Spark driver PID: 1804052; guest PID is in that directory's guest.pid. Relay status requests aframe131-2, aframe131-3 and aframe131-4 retain progress records.
Workspace transfer server PID: 227558, port 19631. Keep it running until the diagnostic uploads.
Expected archive: /workspaces/kprog-raw/aframe131/aframe131-diagnostic-result.tar.gz.
Estimated completion: 2026-12-06 01:40 UTC; actual completion is indicated by the uploaded archive and Spark done file.
Raw evidence and analysis scripts: /workspaces/kprog-raw/aframe131/.

Exact next step: inspect relay res/aframe131-4.out and the Spark driver/guest once. When the archive exists, run bash /workspaces/kprog-raw/aframe131/finish-analysis.sh < /dev/null. It extracts the retained log, counts instruction visits, maps leading B ranges and aggregates P0x21d0/P0x3318/P0x332c. Inspect histogram.json, instruction-evidence.json and analysis-summary.json, then record the measured cause. Do not start another diagnostic or reload the retained B. Restore the saved chain in the continuation's task worktree only after the measurement identifies a lowering change; regenerate the named request, compare B with bsame.py and claim each changed B before its one verdict load. Stop only this task's transfer server after upload completes.
Blocker: the capture output is pending; no measured lowering change or acceptance has been established. The session ends under the no-wait rule.
