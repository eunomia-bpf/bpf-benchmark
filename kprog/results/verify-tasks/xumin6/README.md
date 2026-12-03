# xumin6 continuation checkpoint

The completed predecessor load for post-M2bWTw is recorded in 9c0caeb27d05b605e61d645782df3ddfeca3622b under kprog/results/verify-tasks/xumin5/. It was refused: invalid write to stack R10 off=-520 size=8; B instruction 8; processed 9 instructions. It used generator 7781c68d5869b526b48467520eb0ab2d18a4bc53 and verification-tool commit 7af777daa2130dff6b77289e410a0e3e1cdbb473.

New generation is active for post-XPJ8Pg from ae605df1597823e07a65a2c59723a20a1a8e27a8. Root PID 1113476; worktree /var/tmp/kprog-worktrees/kprog-xumin6; expiry 2026-12-03T06:42:07Z. The runner automatically loads the newly generated B once and writes done and run-receipt.json. Its run_guest.sh invokes the shared verification script; the runner records that script's revision and hash before and after the actual load.

These counts cover the named 94-request group. Application counts come from the coordinator census.

| Application | Requests | Baseline accepted | Recorded accepted | Recorded refused | Pending load |
|---|---:|---:|---:|---:|---:|
| otel | 5 | 0 | 4 | 1 | 0 |
| tracee | 53 | 0 | 0 | 53 | 0 |
| tetragon | 36 | 0 | 0 | 5 | 31 |

The running request has no new verdict at this checkpoint. programs.tsv retains each completed program's generator revision and compact diagnostic. pending-requests.tsv includes the active request. Source and runtime hashes are retained in logs.tar.gz and checkpoint.json.

Zero production lines and zero test lines changed. P and the checker are unchanged. Zero timing runs occurred. The sparse dependency directories and read-only vendor/libbpf bind mount are present in the worktree. The worktree remains available for the running generation and its single automatic load.

Raw output: /workspaces/kprog-raw/xumin/xumin6/. result.md gives the next step.
