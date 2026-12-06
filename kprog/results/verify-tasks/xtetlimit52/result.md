Production commits: none. Receipt: kprog/results/verify-tasks/xtetlimit52/.
Tetragon: accepted 0/14 -> 0/14; refused 14/14 -> 14/14.
Retained B at 0d5f46f04a: B31921/P0x1d30, 16,777,217 processed, frame 504 B rounded 512 B.
Completed capture analysis: B31920/B31921 have 539 visits; B31923..31925 have 538; local mask operands are constant. B31917/31918 have no samples.
538 reconstructed entry snapshots show fp-104 in six value domains and fp-96 in nine domains with scalar identities omitted. The local metadata payload is constant; inherited scalar/address state differs.
Validation: five local-domain rows exactly match predecessor counts and values. No capture, regeneration, comparison or load was performed.
Restored stack saved at /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit52-20261206T020921Z; task worktree removed. No background jobs.
Next: trace reaching full-word stores at -216/-208 through the counted loop and prove scalar facts across finite indexed partial writes; then generate, bsame, claim/load changed B once.
Blocker: incoming source cell_tags is empty and incoming_scalar_word excludes indexed operands; observations do not prove complete-word scalar state on every source path.
