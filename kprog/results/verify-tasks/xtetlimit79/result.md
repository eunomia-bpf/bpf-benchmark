Unlanded production candidates:
496285097b Restore full-count lowering for frame-state diagnosis.
7a78381bc4 Keep aligned partial scalar stores in a narrow cache entry.
3f9e5f2f82 Materialize narrow scalar zero flags with bounded subtraction.
fe349d6a9c Materialize Boolean fold mode with a narrow zero flag.
Tetragon accepted 0/14 -> 0/14; refused 14/14 -> 14/14 on retained landed source. No other application generated or loaded.
Consumed fe349d6a9c generation and first-load outputs: post-13aOPX refused at B36782 after 16777217 processed; post-1O5BCt retained that indexed refusal. Frames 504 B, rounded 512; 69156 instruction slots each. No repeated claim or ordinary load.
B36782 reads the temporary stack word of the inline 32-bit load at P0x21ba, following B36781 probe_read_kernel. instruction-evidence.json records the BTF mapping basis.
Diagnostic-only capture PID 697491 runs /workspaces/kprog-raw/xtetlimit79/diagnostic/run.sh, started 07:40:38Z; expected complete by about 07:47Z. Outputs: exit, analyze.exit, summary.json, histogram.json, full-state.log.gz and verdicts/. The indexed ordinary verdict stays unchanged. No state-class result is asserted while pending.
Worktree xtetlimit77 saved/dropped at 07:42Z to /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit77-20261206T074200Z/. Compiler scratch /var/tmp/kprog-tmp/xtetlimit78 removed after mapping; raw objects/logs stay.
Exact next step: read diagnostic completion and histogram, measure remaining Boolean-fold classes at mapped instructions, then record the cause. If a further change is needed, restore the four candidates in a fresh wt.sh worktree, change only the measured lowering, regenerate the two refused representatives, compare with xtetlimit78 objects, and use indexed first loads. Land on a named gain, then cover the other twelve. Blocker: diagnostic still running; no other independent step remains.
