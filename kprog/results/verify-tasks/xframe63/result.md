# x86 frame cohort continuation

Status at 2026-12-05T17:12:17.331837+00:00: 15 of 52 requests have measured B at source 9f1f7cd83b5b389ed13cc0cf5376f790c603c00f; 37 missing generations are running. This session reaches the running-job handoff named in the prompt. Production changes, production commits, landings, claims and new checker loads: zero.

Restored /var/tmp/kprog-worktrees/kprog-xframe63 at the pinned source after the lab restart. The first request's transitive source-content identity and both generation-tool hashes match xframe62/source-identity.json. Restarted only the 37 requests lacking gen.json. The 15 completed xframe61 objects are reused; xframe62 has zero completed generation records.

All 15 completed B compare different from their retained B using bsame.py. Their maximum rounded call chains are 736-896 B, and none fits 512 B. Programs.tsv records all 52 requests, earlier refusal class and instruction, retained B identity, candidate raw SHA-256, comparison and frame measurement. The measured frame is separate from the earlier checker verdict. Measurements.json.gz preserves functions, call graph, source identity and comparison output.

Largest measured chains in the frame class, showing up to three contributors present:
- post-0s9h2j: chain 896 B; trusted_x86_x86_sim_xdp raw 880 B, rounded 896 B; 1 function.
- post-5K7kE9: chain 864 B; trusted_x86_x86_sim_xdp raw 864 B, rounded 864 B; 1 function.
- post-7ApPqO: chain 864 B; trusted_x86_x86_sim_xdp raw 864 B, rounded 864 B; 1 function.
Each listed chain has one contributing function. Largest-chains.json retains the available contributors for every measured frame-class chain.

| Scope | Application | Accepted before -> after | Total | Measured | Pending |
| --- | --- | --- | --- | --- | --- |
| Named cohort | Tetragon | 0 -> 0 | 33 | 15 | 18 |
| Named cohort | Tracee | 0 -> 0 | 19 | 0 | 19 |
| Retained census25 | Tetragon | 68 -> 68 | 116 | | |
| Retained census25 | Tracee | 132 -> 132 | 165 | | |

Application figures retain census25; this task performs no census refresh. The cohort retains 34 frame/call-chain, 10 scalar-memory and 8 other static first refusals with their original B. A candidate exceeding the frame bound receives a measurement; there is no new checker verdict for it.

Running driver PID 20371, generator PID 20374; running-processes.json includes the observed worker and child PIDs. Generation uses three workers on lab CPUs 8-19, with the 6 GB virtual-memory limit scoped to generation only. Guest loads run outside that limit. Start 2026-12-05T17:09:29+00:00; estimated finish 2026-12-05T19:12:35.733333+00:00 (sum retained durations / three workers). Worktree expiry 2026-12-05T20:07:57.657696+00:00; migrate pending work before expiry if needed.

Raw output: /workspaces/kprog-raw/xframe63/generation.log, generation.exit, generation.finished, gen/, requests.tsv, run.sh. Existing objects: /workspaces/kprog-raw/xframe61/gen/ and /workspaces/kprog-raw/xframe62/gen/. Scratch: /var/tmp/kprog-tmp/xframe63/. Source-identity.json records generator content and verification source hashes. No verification guest was launched.

Exact next step: when generation.exit or completed gen/*/gen.json exists, run python3 /workspaces/kprog-raw/xframe63/measure.py. It reads all three generation directories, compares each candidate with its retained B via bsame.py and writes measurements.json. Read bsame's text result; the current CLI exits zero for both same and different.

For each eligible changed B with rounded maximum chain <=512 B, construct recorded inner shapes with /var/tmp/kprog-worktrees/kprog-xframe63/kprog/verify/inner_shapes.py and vindex.request_context using resolved globals and actual packaged verify-b hash. Run vindex.py claim: exit 0 retains its verdict and stops; exit 3 defers; exit 2 requires correcting context; exit 1 permits one first load. Run /var/tmp/kprog-worktrees/kprog-xframe63/kprog/verify/run_guest.sh in fresh outputs outside the generation ulimit, summarize with vlog.py, and add the actual verdict/log once. Same B keeps its retained verdict without a load. Record the verification source commit used, update programs.tsv and counts, and commit via csub/commit.sh. Drop the measurement-only worktree once generation and loads finish; land nothing.

Remaining dependency: 37 running generations. No fitting changed B is presently awaiting a load. This receipt records the permitted running-job boundary.
