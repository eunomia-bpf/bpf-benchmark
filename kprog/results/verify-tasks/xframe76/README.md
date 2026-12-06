# xframe76: next-cell lifetime evidence

The retained packed input for request post-0s9h2j at 76e3eae542 has a frame of 808 bytes and a rounded chain of 832 bytes. The predecessor focused reconstruction of cells319+314 measured 800 bytes, rounded to 800; its complete generation from candidate b1980958e8 is still running. No complete candidate comparison or frame measurement is available at this receipt.

The next four surviving packed cells were inspected on the retained input. Cells334/321/318/316 have respectively 4/6/8/12 full-width reads. None has a read reached solely by its entry zero store. Respectively 2/3/2/2 reads join the entry zero with later packed writes. The first such reads are bb.188251:3, bb.190510:3, bb.192791:3 and bb.192865:5 (zero-based machine-block line indices). `instruction-evidence.json` records their exact reaching stores; `next-cell-instructions.json` records the write contexts. This prevents removing each entry store under the current single-definition reconstruction proof. A future shortening needs a proof for the individual packed halves across these joins.

No production change, regeneration, comparison, claim, load, new verdict or landing was performed by xframe76. Earlier candidate generation continues unchanged. The unmodified checker and its bounds remain the acceptance criteria.

Retained acceptance counts: Tetragon named 0/33 -> 0/33, application 68/116 -> 68/116; Tracee named 0/19 -> 0/19, application 132/165 -> 132/165.

Next: consume xframe75 generation.exit, bsame.log and measurement.json when driver 132961 exits. If the changed candidate rounded chain is at most 512 bytes, use the shared verdict claim protocol and load once, then land xframe75 on a named gain. Otherwise record the full measured frame, save and drop xframe75 before 2026-12-06 02:43:46 UTC, and implement a byte-level packed-half lifetime proof in a fresh task worktree. Existing candidate commits remain in the object store. There is no unique-reaching entry-zero lifetime to remove in the four inspected cells.

Running process group 132959, driver 132961, shaping process 203059. Outputs: /workspaces/kprog-raw/xframe75/{generation.exit,bsame.log,measurement.json,measurement.finished}. Completion time is not established; the predecessor 00:20 UTC estimate has passed. The worktree stays attached to this running generation and expires at 02:43:46 UTC. No process from the predecessor was stopped.
