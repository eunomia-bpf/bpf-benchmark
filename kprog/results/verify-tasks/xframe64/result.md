# x86 frame cohort measurement continuation

Recorded 2026-12-05T19:35:33.454783+00:00. Source 9f1f7cd83b5b389ed13cc0cf5376f790c603c00f. Measured 35/52 requests: 32 different B and 3 same B. Every measured chain exceeds 512 B. Production changes, commits, landings, claims and new checker loads: zero. The same B retain their original refusals. Changed B have frame measurements without new checker verdicts.

programs.tsv records every request, earlier refusal class and instruction, baseline B identity/log, candidate raw SHA-256, comparison, maximum rounded chain and candidate disposition. measurements.json.gz preserves bsame output and per-function frames/call chains. All measured generation metadata record the pinned source with an empty source diff. Verification-tool source identity remains a72f489b5a71e1cec29b89193ec22406389b14ff; no guest was launched.

| Application | Cohort accepted before -> after | Total | Measured | Pending measurement |
| --- | --- | --- | --- | --- |
| Tetragon | 0 -> 0 | 33 | 32 | 1 |
| Tracee | 0 -> 0 | 19 | 3 | 16 |

Retained census25 application counts: Tetragon 68/116 -> 68/116; Tracee 132/165 -> 132/165. These are retained application counts, not a refreshed census. Named-cohort counts remain 0/33 and 0/19.

Largest measured frame-class chains: post-0s9h2j, post-ule59I, post-vH7E0H, each 896 B. Each chain has one contributor, trusted_x86_x86_sim_xdp, raw frame 880 B and rounded frame 896 B; therefore each has one function to list. slot-access.json.gz records all 110 direct eight-byte stack bins per program, including first/last access, definition and read indices. These observed access spans are distinguished from CFG live ranges and allocator slot ownership.

CFG direct-stack byte liveness completed, with full ranges retained at /workspaces/kprog-raw/xframe64/stack-slots.json.gz (158890760 compressed bytes). stack-slots-summary.json records its SHA-256 and scope: the earlier 31-request snapshot's top three post-0s9h2j, post-ule59I, post-5K7kE9. The latest top-three access table additionally covers post-vH7E0H, whose CFG live-in analysis is the next analysis step. slots.py reconstructs direct accesses only; indirect stack references and call-side memory are not reconstructed. No compiler MIR remains for these prior objects.

Generation driver PID 20371 and generator PID 20374 remain in the xframe63 worktree; running-processes.json includes their observed descendants. The receipt measures 35 completed B; 0 additional completed generations await measurement and 17 are still generating at the process snapshot. Generation output /workspaces/kprog-raw/xframe63/gen/, log generation.log, completion generation.exit and generation.finished. Estimated generation finish 2026-12-06T03:38:14.514820+00:00; method and uncertainty inputs are in estimate.json. The worktree expires 2026-12-05T20:07:57.657696+00:00; coordinator continuation must reconcile its running jobs before expiry. It stays in place while those jobs run, with no drop or landing this session.

Exact next step: run python3 /workspaces/kprog-raw/xframe64/measure.py to incrementally measure only pending entries. Read the updated measurements.json and compare candidates via the script's bsame call. Same B stop with their retained verdict. For each changed candidate whose rounded chain fits 512 B, construct actual inner shapes/context using request_context, claim with vindex, stop at retained/reserved-by-other/error, and load only a newly reserved candidate once with xframe63/kprog/verify/run_guest.sh in a fresh output directory outside the generation ulimit; add the actual verdict/log. Retain every earlier verdict. Summarize the retained CFG output and analyze post-vH7E0H, record all 52 rows and application counts, then drop xframe63 when its generation and analysis dependencies are complete. No task waits for running jobs.
