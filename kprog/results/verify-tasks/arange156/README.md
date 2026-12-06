# arange156: retained diagnostic collection failure

Collected the completed arange155 recovery once. The archive contains arange154 worker and guest logs, event format, zero counters and zero trace entries/overruns. Its original diagnostic archive and identity file were absent. Recovery server PID 643353 has exited. This task started no server and stopped no other process.

The observer setup has inconsistent event names: diagnose.py creates arange154_insn, while count_load.c writes arange151_insn/filter and enable. The interposer calls write_file before real_call; write_file exits with status 124 when the path cannot be opened. This source-level attribution explains why the intended event was never enabled. The remaining per-request runtime log was omitted by the preceding recovery archive. Relay arange156-1 requests only those existing files, including their hashes and small contents, to establish the exact runtime failure. It invokes no guest or checker. The request passed bash syntax parsing and was pending at receipt creation.

The recovered guest log records a printf I/O error during event removal followed by an init-shell panic. The runner's success-marker assertion also matches the echoed command, so it reached its counter assertion despite that guest failure. Its counter assertion reports total=0, sequence_gaps=0, first_sequence=0, last_sequence=0. There is no leading counter group for this B to compare with post-fSeJSO. Raw artifacts remain under /workspaces/kprog-raw/arange155/recovered; this receipt retains their small evidence archive.

The retained fbeb27cf07 pair post-3JT6pR/post-7d0EC6 remains refused at B15418 (P0xafc/P0xb00), with 16,777,217 processed instructions. Static frame attribution remains 504 bytes; retained checker logs report stack=480. The preceding post-fSeJSO histogram at ffac362139 retains P0x16b4=4,955,334 and P0x1680=1,876,737, with its 472-byte frame and indexed refusal. No verdict changes.

Counts before -> after: named 0/4 -> 0/4; Tetragon cohort 0/17 -> 0/17; Tracee cohort 1/6 -> 1/6; supplied arm64 census reference 264/349 -> 264/349. The earlier arange155 receipt separately retains its 263/349 reference. No census was run. Generation 0, new loads 0, claims 0, production changes 0. No task worktree was needed because histogram-dependent compiler work remains blocked.

Exact next step is in result.md. Collection-failure evidence, rather than a guessed lowering change, is the result of this step.
