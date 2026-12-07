Tracee post-xKDiTz: textual initial LLVM emission

Candidate 670b84d864, committed in /var/tmp/kprog-worktrees/kprog-agenerr145, not landed. Restores saved candidate 52354db678 and changes initial frontend emission to -S -emit-llvm; the existing simplifycfg/O2 pipeline consumes textual LLVM IR. Native semantics, one input sample, exact 64-bit native coordinates and debug metadata remain.

Focused checks passed: 100000 snapshot cases and equivalent checked sections/BTF for textual versus bitcode emission. The full initial textual module was emitted successfully: 628292269 bytes, 6 functions, 1 debug compile unit, 562217 debug locations. The previous WriteBitcodeToFile failure is passed. Peak generation RSS will be in generate-time.json when the active job exits; generation retains the 6291456 KiB virtual-memory cap.

At 2026-12-07T04:39:39.043800+00:00, opt-18 is running in the existing pipeline. No final B or new verdict exists yet. Comparison, claims and loads: 0. Generation PID 1128521; expected finish within 10 minutes, or generation.log records the next allocation failure. Output /workspaces/kprog-raw/agenerr145/candidate/<run>-post-xKDiTz/; completion generate.done; process-tree peak RSS generate-time.json.

Transfer server PID 1130447, port in /workspaces/kprog-raw/agenerr145/port.txt; serves only this task's load inputs. Workspace address read with hostname -I: 10.42.1.20. No relay request has been queued.

Counts before -> after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1 (generation pending). Application totals remain with coordinator census. Retained refusals at 60ba1829a8 and 9066338d1e each processed 16777217; first refusal B19895/P0x2f54 and B19702/P0x39b0 respectively. Retained instruction evidence stays with those B; no repeat load.

NEXT: Once generate.done exists, run bash /workspaces/kprog-raw/agenerr145/resume.sh. It summarizes generation; failure records diagnostic frames, success compares the generated B using bsame.py, claims with vindex.py and queues agenerr145-1.sh for one Spark load only when reserved. Then collect the result archive using python3 /workspaces/kprog-raw/agenerr145/driver.py --collect, summarize with vlog.py, record peak RSS and the verdict, and land on a named gain using wt.sh land agenerr145. If generation fails or no gain, save/drop the candidate with wt.sh drop agenerr145 after the job exits. Stop only task server PID 1130447 after transfers finish. Worktree created about 04:36 UTC; continue immediately and land/drop before 07:36 UTC (3-hour TTL).

Raw output: /workspaces/kprog-raw/agenerr145/. Candidate and verification tools commit: 670b84d864. No production changes landed. Remaining dependency: active generation. This session ends with the job recorded under the no-wait rule in COMMON.md.
