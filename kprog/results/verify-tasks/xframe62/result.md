# x86 frame cohort continuation

Status: 15 of 52 requests have a measured B at source 9f1f7cd83b5b389ed13cc0cf5376f790c603c00f; 37 pending requests are generating in the retained task worktree. The background-job handoff boundary is reached. Production changes, production commits, landings, claims and new loads: zero.

Stopped the authorized xframe61 driver 949353, generator 949356 and six descendant processes at 2026-12-05T16:52Z. Exact process identities are in stopped-processes.json. Kept /workspaces/kprog-raw/xframe61/ intact. Dropped xframe61 before its 17:25Z expiry, preserving its worktree state at /workspaces/kprog-raw/worktrees-saved/kprog-xframe61-20261205T165230Z.

Created /var/tmp/kprog-worktrees/kprog-xframe62, detached at the same source 9f1f7cd83b5b389ed13cc0cf5376f790c603c00f. Checked generation source-content and tool identities against a completed xframe61 request. Restarted exactly the 37 requests lacking gen.json into /workspaces/kprog-raw/xframe62/gen. Generation runs three workers on CPUs 8-19 with the 6 GB limit scoped to the generation subshell. Guest loads have not started.

The completed cohort contains 15 Tetragon B. bsame reports different for all 15. Their measured maximum rounded call chains are 736, 864 or 896 bytes; none fits 512 bytes. The table preserves the actual earlier first-refusal class and instruction rather than assigning a new stock-checker verdict to a frame measurement. The 52 retained first refusals comprise 34 stack-frame/call-chain bounds, 10 scalar memory accesses and 8 other static refusals. Each earlier verdict stays with its B and original generating commit.

| Scope | Application | Accepted before -> after | Total |
| --- | --- | --- | --- |
| Named cohort | Tetragon | 0 -> 0 | 33 |
| Named cohort | Tracee | 0 -> 0 | 19 |
| Retained census25 | Tetragon | 68 -> 68 | 116 |
| Retained census25 | Tracee | 132 -> 132 | 165 |

These application figures retain census25; this task performs no census refresh. Measured/pending Tetragon: 15/18; Tracee: 0/19. Programs.tsv has all 52 requests, retained B identity, actual first refusal, candidate raw SHA-256, comparison and rounded frame chain. Measurements.json.gz retains section/function frames, call graph and complete candidate generation identity. Candidate raw SHA-256 identifies exact ELF bytes; bsame comparison uses its canonical checker inputs.

Running driver PID 1091372, generator PID 1091375, generation worker roots 1091454, 1091455, 1091456 at the receipt observation. Descendants may change as requests complete. Running-processes.json records the observation. Expected generation finish: 2026-12-05T18:56:10.733333+00:00 (estimate from all 37 retained generation durations / three workers). Worktree three-hour expiry: 2026-12-05T19:52:30.974889+00:00. The coordinator must migrate pending work before that expiry if generation remains active.

Raw paths: /workspaces/kprog-raw/xframe62/generation.log, generation.exit, generation.finished, gen/, requests.tsv, run.sh. Completed earlier objects stay in /workspaces/kprog-raw/xframe61/gen/. Scratch: /var/tmp/kprog-tmp/xframe62/. Source-identity.json records the pinned generator, shared verification commit and packaged verify-b hash; there are no new-load verification observations.

Exact next step: inspect generation.exit and gen/*/gen.json, then run python3 /workspaces/kprog-raw/xframe62/measure.py. It reads cohort.json and completed objects from both generation directories, compares each with its retained B, and writes measurements.json. Interpret bsame's text: its current CLI exits zero for both same and different. Frame extraction follows xframe56 measure.py, includes executable sections, subprogram symbols, call relocations and r10-relative accesses, and rounds every function to 32 bytes (minimum 32). No compiler or loader change is made.

For each row with status eligible (different B, maximum rounded chain <=512), construct its recorded inner shapes using the retained worktree's kprog/verify/inner_shapes.py, then vindex.request_context with the actual packaged verify-b hash and resolved globals. Run vindex.py claim and stop on retained exit 0 or busy exit 3. Only exit 1 authorizes its first load. Use retained worktree kprog/verify/run_guest.sh in a fresh output directory, outside the generation ulimit, record the shared verify_guest.py commit actually used, and add the resulting accepted/refused verdict with its log once. Same B keeps its retained verdict. Summarize logs with vlog.py. Update programs.tsv and application counts, then commit the continuation receipt with csub/commit.sh. Drop this measurement-only worktree after generation finishes; land nothing.

Remaining dependency: 37 background generations; no fitting changed B is currently awaiting a load. This receipt records the permitted running-job boundary.
