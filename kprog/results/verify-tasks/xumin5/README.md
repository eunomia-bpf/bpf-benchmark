# xumin5 generation checkpoint

Checkpoint: 2026-12-03T03:28:24.265104+00:00. Source snapshot: 7781c68d5869b526b48467520eb0ab2d18a4bc53.

A new task worktree was created and generation started for pending Tetragon request post-M2bWTw. No new verifier verdict existed at this checkpoint. The running script proceeds to one stock-verifier load after generation succeeds. Its load uses the worktree run_guest.sh and records the actual verification-tool commit, tree and before/after script hashes. The selected request and native hash are recorded in checkpoint.json and raw source.json.

The table retains the predecessor's 62 loaded records, generated at c44616c3546439a569a4f9fc50bf92744dd3d2c9. The baseline verification-tool commit is 5645855f3c. No new load has a verification-tool revision yet.

| Application | Named requests | Baseline accepted | Recorded accepted | Recorded refused | Pending load |
|---|---:|---:|---:|---:|---:|
| otel | 5 | 0 | 4 | 1 | 0 |
| tracee | 53 | 0 | 0 | 53 | 0 |
| tetragon | 36 | 0 | 0 | 4 | 32 |

Generation initially recorded four setup failures: the sparse checkout omitted the tracked wire header and loader source, then the libbpf submodule headers. The task sparse checkout now includes kinsn/module/include, kprog/libnativeloader, kprog/formal/generated and kprog/formal/c. The existing vendor/libbpf checkout is bind-mounted at /var/tmp/kprog-worktrees/kprog-xumin5/vendor/libbpf; it must be unmounted before the worktree is removed. No source copy or submodule clone was created.

The job is active at this checkpoint (root PID 1060950), in whole_word_spills.py when last inspected. Its raw output is /workspaces/kprog-raw/xumin/xumin5/. Task worktree: /var/tmp/kprog-worktrees/kprog-xumin5. Worktree expiry: 2026-12-03T06:11:45.790234+00:00. Continue the existing job rather than generating this candidate again.

Zero production lines, zero test lines and zero timing runs. P and the checker are unchanged. The worktree remains active for the next short session.

The 30 retained Tracee first-refusal mappings point to different native PCs from the predecessor's earlier map-byte reads. This comparison does not classify the actual first refusals as P-side. The most common retained Tracee class is scalar memory access.

result.md gives the exact next step. programs.tsv and pending-requests.tsv preserve predecessor records and identify all 32 requests awaiting a new load. Application-wide counts remain the coordinator census's responsibility.
