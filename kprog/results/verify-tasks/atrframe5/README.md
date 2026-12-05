# Tracee arm64 caller-bound state evidence

See result.md for counts, measured cause, producer observations and the exact continuation. states.tsv counts normalized annotated post-states separately from visits lacking annotations. state-differences.json.gz retains normalized states and entry samples; states.py reproduces the extraction from the retained atrframe4 capture. native-instruction-evidence.txt retains reconstructed P instruction comments. source-evidence.json preserves inspected source spans. identity.json records hashes, commits, the saved candidate and job state.

Production candidate 59f2d3b043 was saved with wt.sh drop, without landing. Production delta +5/-13, freeze-evidence row +1, tests zero. New generations, loads and captures: zero. The task worktree is removed. No job remains running.
