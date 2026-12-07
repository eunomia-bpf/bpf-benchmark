aframe289: finite merged indices resolved; captured storage remains. No named gain or checker verdict was added. Candidates were saved and the worktree removed.

Commits (unlanded):
- 359f85e7f94d0b213a519af9b188667138ca4b63 Resolve finite merged indices before arm64 scalar replacement (production 120 additions; fixture 106; freeze records 3).
- 103882b595 Check BTF preservation for merged offset projection (fixture 19 additions/1 deletion).

All 9,396 table indices resolve through constant-leaf PHI/select graphs. 65,536 fixture executions agree and emitted BTF bytes match. LLVM entry allocations remain 1,372 / 12,030 bytes; the 760-byte table and the other pinned objects remain captured. The table-to-helper-capture field relationships are recorded in instruction-evidence.json and capture-offsets.log.

Backend emission is running under driver PID 1251944, child llc PID 1252142, started approximately 06:36Z. Its expected finish is 06:43Z on 2026-12-07; actual completion may be later. Outputs: /workspaces/kprog-raw/aframe289/codegen-finished.json, codegen-resource.json and codegen-1.log.gz. No B exists at receipt time.

| Application | Before | After |
| --- | ---: | ---: |
| bcc | 23/23 | 23/23 |
| cilium | 28/28 | 28/28 |
| katran | 1/1 | 1/1 |
| otel | 6/13 | 6/13 |
| tetragon | 66/115 | 66/115 |
| tracee | 140/169 | 140/169 |
| Total arm64 | 264/349 | 264/349 |
| Named post-5VMIVk | 0/1 | 0/1 |


The chain is saved at /workspaces/kprog-raw/worktrees-saved/kprog-aframe289-20261207T064053Z; candidate-commits.tsv lists all 14 commits. Raw paths: /workspaces/kprog-raw/aframe289/. Source pass revision is 359f85e7f9 applied to the exact retained typed module, not a new full frontend generation. No bsame comparison, claim or load occurred because no B was emitted. No production candidate landed.

Exact next step: Read codegen-finished.json when present, then run python3 /workspaces/kprog-raw/aframe289/summarize.py once to record machine object bytes and the first source diagnostic. Restore the 14 saved candidates through 103882b595 in a new task worktree. At arm64_l_27f8 / line 35606, trace the captured table-field addresses through the helper: table offsets 16/24/32/40/48/56/64/72 feed capture offsets 88/64/72/16/24/80/96/104. Establish helper read/write and alias effects, then snapshot only proven read-only slot values at the helper boundary, or split non-observable table slots into individual storage. Keep mutable/escaping slots faithful. Apply that reduction to the retained typed module, emit B, measure rounded direct-call chains (512-byte limit), compare against the retained B using bsame.py, then vindex claim and one 16 GiB guest load only for reserved/different B. A retained or busy result gets no load. Land only on the named gain; retain all verdicts.

Blocker: captured table-slot addresses require helper alias/read/write analysis before region-local storage. Receipt: kprog/results/verify-tasks/aframe289/README.md.
