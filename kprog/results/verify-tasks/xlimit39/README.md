# xlimit39: numeric byte-copy state capture

Tracee post-g3rXmG retains 0 accepted / 1 refused before and after. Other applications have zero generation and zero loads; full application counts remain with the coordinator census.

Candidate a2447bcd18639fa1a8d325a4246b2694e64a0ca7 was restored cleanly in a task worktree at 363de3ced95d4641732be72d16059abb06be2f8e. Its two production files contain +31/-15 lines. The worktree was saved to /workspaces/kprog-raw/worktrees-saved/kprog-xlimit39-20261205T160053Z and removed. This task lands zero production changes.

The verdict index returns the retained xlimit38 refusal for the exact object: B111963 after 16,777,217 processed instructions, with a 480-byte rounded call chain. This task generates zero B and performs zero standard loads. The explicitly requested diagnostic capture is separate from that retained verdict.

One diagnostic was launched at 2026-12-05T16:00:53.129249+00:00, PID 1041895, using the xlsframe13 state logger and a runner without a debugfs mount. It uses CPUs 8-11, a four-CPU 16-GiB guest, and no generation memory limit around the guest. Verification-tool commit: c65d03ba6587a59916d4e33853e8757c12664b10. launch.json records tool/object hashes, context, process snapshot and output markers.

Raw outputs are under /workspaces/kprog-raw/xlimit39/diagnostic/. run.sh records guest/analyzer exits, extracts the 12 most visited instructions and sampled state differences into histogram.json and diagnostic-summary.json, retains the native copy-call mapping, and compresses a state log larger than 100 MB. Shell and analyzer syntax checks passed. Estimated completion: 2026-12-05T16:08:53.129249+00:00; the previous capture took 333 seconds, with extra time estimated for analysis and compression.

The continuation starts from result.md. The task ended at the background-capture dependency without waiting.
