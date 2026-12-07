Tracee scalar tag transfer independent of helper status

Prior pipeline agenerr137 completed. B at 70bc11267a and B at 2264282c05 compare same with the retained agenerr135 B: refused at B32029/P0x2e3c, 16,777,217 processed instructions, frame 392 B. No claim or load was repeated.

Candidate 8b30b64c18d4754e0f2ff8287c00473418bc64e9 restores the saved tag-lifetime and fixed-slot prerequisites. The P0x3540 probe_read_user call uses the runtime helper result as COPY; a nonstack source makes every destination tag scalar independently of COPY. The lowering now selects the fixed logical slots for this case, preserving native byte writes, helper calls, live tags outside the range, stack copies and the original out-of-capacity path. Differential checks passed 1,187,340 transfers; packed-tag checks passed 8,192 executions across 512 capacities.

Counts before -> after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. Application totals come from the coordinator census.

Pipeline running; source candidate is in its task worktree.

Generation and verification source: 8b30b64c18d4754e0f2ff8287c00473418bc64e9.

Recorded 2026-12-07T03:02:14.626495+00:00. PIDs {"generate": "992413", "loadserver": "992414", "pipeline": "993275"}. Workspace address 10.42.1.20. Only generation has a 6 GiB limit; the guest has 16 GiB.
Expected outputs: /workspaces/kprog-raw/agenerr138/generate.done, records.json, static-frame.json, agenerr138-000-result.tar.gz, pipeline.done or pipeline.error. Remote directory /home/yunwei37/kprog-verify/agenerr138. Pipeline deadline: 2026-12-07T03:27:14.605251+00:00.

NEXT: Read pipeline.done or pipeline.error and records.json once after the pipeline exits. The pipeline compares B, claims only a different B, loads once, records the verdict, and lands on acceptance or saves and removes the worktree on refusal. Do not repeat completed claims or loads.
Blockers: none.
