xframe182 completed 2026-12-07: measured cause recorded with instruction evidence.

Generated B at unlanded 4fac9fcf36103c67eb974ce9b5b3802fafacb574 differs
from retained xframe178 B. The inherited driver stopped at its layout check.
This task completed the missing first load: claim reserved (1), checker
refused, add succeeded (0). Exactly one checker load; no regeneration or
repeated comparison, claim or load. Generation had succeeded in 5,832.0 s
under 6 GiB; frame 840 B, rounded 864 B, 1,114,271 instruction slots.
First refusal: B1 / compiler frame initialization before native P /
2 processed, zero store at R10-824 (8 bytes). BTF: function declaration,
line 80. Earlier: B336894 / P0x3e7 / 416 at 40253dc308; earlier retained
B61083 / P0x2d8 / 74,539. Each keeps its own verdict.

Counts before -> after (supplied snapshot; no census):
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.

Candidates d85a0b9e57 and 4fac9fcf36 remain unlanded. xframe181 saved and
dropped: /workspaces/kprog-raw/worktrees-saved/kprog-xframe181-20261207T094442Z.
Receipt: kprog/results/verify-tasks/xframe182/README.md.
Raw evidence: /workspaces/kprog-raw/xframe182/. No background jobs remain.
Consumed compiler intermediates removed; raw B, logs and metadata kept.

Exact next step: a new task worktree reduces compiler-private frame extent
to at most 512 B, preserving zero initialization, native scalar values,
typed spill lifetimes and scalar representation at P0x3e7; generate only
post-0s9h2j, compare with xframe181 B, claim, and load changed B once.
Blocker to landing: B at 4fac9fcf36 is refused during frame initialization.
