# xspill session result

Snapshot: 2026-12-04T00:41:50.309127+00:00. Source worktree: /var/tmp/kprog-worktrees/kprog-xspill, HEAD 5906dd48b07480d61ae8406d205ed9d607b1991f. The worktree is clean. Production changes: 0. It remains active for pending compiler jobs and has not been landed or dropped.

Committed milestones:
- a5049016aabbd34fa62959c4bc614964edaf2d67: arm64 compiler options, four first loads, one retained verdict.
- 5bb76cd06e38a3767b85d5bab1721860b89373f3: four x86 default B first loads and refusal evidence.

Named retained acceptance counts before -> after this session:
- x86 Tetragon: 1/3 -> 1/3 (post-Gx6qG2 retains its earlier accepted version).
- x86 Tracee: 0/2 -> 0/2.
- arm64 Tracee: 1/5 -> 1/5 (post-bVURI0 retains its earlier accepted version).
Application-wide counts come from the coordinator census; no census was run here.

The arm64 selected trials are 0 accepted / 5 refused, from four new loads and one retained matching verdict. The four x86 default trials are 0 accepted / 4 refused. Each B keeps its own verdict. post-Gx6qG2 direct-llc trial: refused. See Gx6qG2-vlog.tsv.

The post-Gx6qG2 direct-llc trial reduced direct B frame access from 1312 to 1136 bytes at source 5906dd48b0; its B17 fp-520 refusal and processed=18 are recorded in Gx6qG2-vlog.tsv.

Compiler measurements at this snapshot:
- post-EFJCpH: primary 8/8, supplemental 1/3.
- post-Gx6qG2: primary 8/8, supplemental 3/3.
- post-MtIuQx: primary 8/8, supplemental 3/3.
- post-cFmuAG: primary 8/8, supplemental 3/3.
- post-JnVyYp: primary 1/8, supplemental 0/3.

The x86 measurement rows describe MIR before the existing spill packing. The arm64 rows describe the final allocated frame. Final B are emitted through the existing full frame pipeline. post-JnVyYp frame accounting is queued with a 65536-byte accounting cap for MIR output only; ordinary object generation retains its 4096-byte compiler limit and stock loads retain the kernel's 512-byte bound. Its default MIR input has 48 default objects (384 bytes), 1653 spill objects (7416 bytes), and 214 lifetime-start/end lines.

Next step:
1. Read /workspaces/kprog-raw/xspill/Gx6qG2.log and its Gx6qG2-verdict.json. Continue the first comparison/load only if its journal has not completed; completed B use the shared verdict index.
2. Continue /workspaces/kprog-raw/xspill/probe.log and probe-resumed.log, probe-extra.log, and default-x86.log. Primary and supplemental option rows are post-REQUEST-options.json and post-REQUEST-extra-options.json. The primary measurement resumes from completed rows after post-EFJCpH finishes.
3. After extra-probe.done and default.exit, compile-selected.py materializes the best measured remaining choices and writes selection.done. It reuses already selected requests. Compare each new B with the most recent retained B using bsame.py, query vindex before a first load, then add its actual verdict.
4. On an accepted gain with no accepted loss among affected B, implement the measured choice in the worktree's kprog/verifier_shaping.py::frame_allocation with the requested default-frame >512 gate, generate the pilots from that source with kprog/verify/gen.py, compare, load each new B once, commit with the design sentence and land through wt.sh. Otherwise record final refusals, drop xspill after its jobs end, and commit the final receipt.

No production fallback has passed the acceptance condition in this snapshot. The remaining obstacle is B's compiler-private frame and unfinished compilation. The checker, kernel and P remain unchanged. No timing run occurred.

Active roots and children are in processes.json. Root PIDs: {"Gx6qG2": 3235567, "default": 3172068, "probe": 3251565, "probe-extra": 3232412, "resume-probe": 3246793, "selection": 3239885}.
Estimated completion from the observed option times: primary post-EFJCpH about 00:40 UTC; post-JnVyYp generation and option rows about 00:55-01:30 UTC; remaining selection about 01:30-01:50 UTC on 2026-12-04. These are estimates, not completion records. The Gx6qG2 selected trial completed at this snapshot. The xspill worktree was created at 2026-12-03T23:41:49.390280+00:00 and must be landed or dropped before its three-hour TTL at 2026-12-04T02:41:49.390280+00:00.

The Gx6qG2 wrapper temporarily owns a stopped supplementary compiler while it emits and loads its B; its EXIT trap resumes only that PID. Leave that ownership intact. All active generation and load work stays at three processes or fewer, on CPUs 8-19, with 6 GiB process limits.

Raw artifacts, contexts, original/default/selected B, comparison records and verifier logs remain under /workspaces/kprog-raw/xspill/. Compiler products needed by pending jobs remain under /var/tmp/kprog-tmp/xspill/. The Spark guest completed and its transfer server was stopped.
