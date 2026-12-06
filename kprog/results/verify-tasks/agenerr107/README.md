Production candidates (not landed):
a63f40de73307d3f642c70c4313b551f9c1f470f Keep the arm64 stack-byte-32 tag in its own logical slot.
346e03caa9 Parse arm64 tag updates once before inlining.
Previous B at 6de072b824: refused B19818, P0x4e10, processed=4750368.
Generation at a63f40de73: clang frontend allocation failure under 6 GiB; no B and no load.
Independent tag-array validation: 512 capacities, 307200 updates; BPF compilation passed.
Tracee 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1 (candidate verdict pending).
Running generation PID 722149, transfer server PID 722150, pipeline PID 722151.
Outputs: /workspaces/kprog-raw/agenerr106/generate.done, pipeline.log, records.json, finalize.done, receipt-commit.log.
Expected finish around 08:25 UTC; worktree agenerr106 TTL ends 10:51 UTC.
Next: read finalize.done and receipt-commit.log; summarize the new log with vlog.py. The running pipeline compares with bsame.py, stops on retained/busy claims, loads changed B once, indexes its verdict, and lands on a named gain or saves/drops otherwise. Do not repeat a claim or load. If interrupted, continue from its durable records.
Blockers: pending generation and its one-bytecode verdict.
