# Tetragon processing-limit state capture

The 14 x86 Tetragon requests in programs.tsv have one B identity, fad6168a125097b7d54b9fab9196a400804f365fe73972896251fef471a8d66c, generated at e5269a26719876276a0d0706dac846c272e3fd10. Each retains the sregen1 recorded refusal at B66460 after 16,777,217 processed instructions. The requested cohort has 0 accepted and 14 refused before this session and 0 accepted and 14 refused at handoff.

The representative is post-13aOPX. A separate diagnostic capture started at 2026-12-05T15:57:42Z with PID 1037422, using the retained B, original inner-map shapes from /workspaces/kprog-raw/sregen1/inner-x86, and the existing xlsframe13 state_log.c / state_log.so capture. Its outputs are in /workspaces/kprog-raw/xtetlimit1/diagnostic. The capture is outside the generation address-space limit and uses CPUs 8-11 with a 16 GiB guest. Its diagnostic result is recorded alongside the indexed verdict; that indexed verdict remains unchanged. No B was generated and no production source was changed.

The B66460 BTF line record names x86_sim.h:269, KPROG_X86_ALU_RESULT_INTO. The pending histogram, register differences and P mapping determine the measured cause. mapping.py reads the retained B's BTF records; analyze.py writes histogram.json and diagnostic-summary.json after the guest returns. Logs over 100 MiB are compressed after analysis. The verification reader was /workspaces/repository/kprog/verify/verify_guest.py at the invocation; its file hash is in result.md.

The task worktree was created at 3428c53c6e and dropped with zero production edits. The next session begins with the exact files and steps in result.md.
