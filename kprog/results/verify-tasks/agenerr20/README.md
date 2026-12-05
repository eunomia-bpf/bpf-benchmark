# Tracee state-log capture receipt

Commits retained: candidate 2e91a00da0c256d7d1c9e43529d625f60cca0c08; round-verdict receipt dfb9f410762fd953425b3583f89dd31cc35c39ec. No production change landed in this session.

Named Tracee cohort post-BYpc61, post-JKA8lH, post-xKDiTz: before accepted 0/3 and refused 3/3; after accepted 0/3 and refused 3/3. Application totals remain with the coordinator census. All three indexed candidate refusals remain attached to their B and source commit. This session performed zero new verdict loads and one separate diagnostic load of post-BYpc61.

The diagnostic changed logging options only: level 2 plus statistics and fixed-prefix mode (14), with the existing 536870912-byte buffer. B, maps, globals, kernel, and loader binary kept their recorded identities. The diagnostic returned ENOSPC and log_true_size 4294967295. The saved C-string prefix is 46 bytes: function entries followed by `Live regs before insn:`. It contains zero instruction records, so the histogram has zero entries. A state-growth instruction and differing registers or stack slots have not been measured. The earlier indexed processing-limit verdict remains unchanged. Exact identities, summaries, and raw paths are in evidence.json and /workspaces/kprog-raw/agenerr20/.

The syscall capture saved the buffer through its first NUL. state_log-used.c preserves that implementation. state_log.c now writes the complete allocated buffer; this change has not been run. diagnose-used.py preserves the executed runner. analyze.py extracts instruction visits and differing register or stack-state samples. map_source.py reconstructs the candidate C from its proof object. Prior refusal B27365 maps to generated line 55695, P 0x49c4 (`ldr x14, [x13, #8]`); that is source-position preparation, not a measured state-growth target.

Two startup attempts ended before a program load: the first used a read-only-root mount point and the second selected an empty request table. Their Spark logs remain guest-initial-mount.log and guest-empty-request.log. The corrected diagnostic archive is retained on the PVC. The Spark diagnostic driver finished and uploaded its archive. No generation or load is pending.

The agenerr18 worktree was dropped with wt.sh after zero named gains. Its commits and patch are saved at /workspaces/kprog-raw/worktrees-saved/kprog-agenerr18-20261205T114056Z. The diagnostic transfer server was stopped after collection.

Next step: create a fresh diagnostic directory and start from /workspaces/kprog-raw/agenerr20/state_log.c, diagnose.py, and analyze.py. Capture the complete allocated log buffer, retain all bytes past the first NUL, and inspect the resulting state-record count before choosing any generator change. Record another diagnostic separately if commissioned. Once a measured target exists, restore the saved candidate through wt.sh, implement that reduction, generate only these three unresolved requests with generation-only 6 GB limits, compare with bsame.py, and use vindex claim/add for each changed B. Land only when the named cohort gains. Do not reload any indexed B for a verdict.

Blocker: the authorized full-state diagnostic yielded no captured per-instruction states. There is no measured reduction target yet.
