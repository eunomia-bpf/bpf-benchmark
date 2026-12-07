# aframe289: constant-offset resolution and captured storage

Candidates 359f85e7f9 and 103882b595 are committed, saved and unlanded. The named request post-5VMIVk has no new checker verdict. This step resolves finite merged indices before scalar replacement and records why the remaining storage needs a helper-boundary transformation. It does not establish a storage reduction.

The retained typed module from faa2c4586c (SHA256 c23d86398502714cc9630b12b3b3a7d621f38d761b23c36f3b94b80a0c8b178e) was transformed by the worktree-built optimizer at 359f85e7f9. Full frontend generation was not repeated. All 9,396 nonconstant GEPs directly referencing the 760-byte table feed loads; 8,971 indices are PHIs and 425 are selects. The finite-constant projection pass resolves these to selected constant addresses. Ordinary loads from proven nonescaping storage can select values read from in-range fields. Dynamic/cyclic indices and volatile/atomic operations retain their access behavior; escaped storage retains selected-address loads.

The focused semantic fixture agrees for 65,536 executions, retains volatile operations and dynamic/cyclic accesses, checks the escaped-storage case, and emits identical .BTF bytes before and after projection. Module verification passed. Final transformation took 10.147 seconds at 1,198,464 KiB; scalar replacement took 15.181 seconds at 1,249,788 KiB. The entry still has 1,372 LLVM allocations totaling 12,030 bytes, including the 760-byte table. Earlier address-only and unrestricted-private-load diagnostic forms also retained these allocations; their separate logs remain under raw/address-only and raw/load-selection. The final production candidate restricts speculative loads to nonescaping storage.

The table's field addresses are stored into the existing 128-byte helper capture at generated line 35606. Eight measured table-to-capture offset pairs are 16→88, 24→64, 32→72, 40→16, 48→24, 56→80, 64→96 and 72→104. The helper's corresponding pointer values are used by loads and, at capture offsets 64 and 72, pointer PHIs. Storage sizes 216/248/248/512/80 have addresses stored into table offsets 0/576/584/632/720. These are the recorded pointer relationships; a region-local storage rewrite still requires the helper's alias/read/write analysis. Blanket lifetime shortening is not justified by these observations.

Backend emission is running under driver PID 1251944, child llc PID 1252142, started approximately 06:36Z. Its expected finish is 06:43Z on 2026-12-07; actual completion may be later. Outputs: /workspaces/kprog-raw/aframe289/codegen-finished.json, codegen-resource.json and codegen-1.log.gz. No B exists at receipt time.

The predecessor machine-frame measurement remains 409 objects / 4,536 bytes, with the conservative liveness approximation pinning 408 objects / 4,534 bytes. These are distinct from LLVM allocation bytes and from assigned/rounded call-chain sizes. No B has been compared or indexed, no claim has been taken, no guest has been started, and no acceptance or refusal was added. The backend load is outside any guest pipeline; its own generation process has the 6 GiB limit.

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

Counts are inherited from aframe282. Candidate commits are listed in candidate-commits.tsv. The worktree was saved and removed at /workspaces/kprog-raw/worktrees-saved/kprog-aframe289-20261207T064053Z. Production 359f85e7f9 adds 120 lines across two compiler files, 106 fixture lines and 3 freeze-record lines; test commit 103882b595 adds 19 fixture lines and deletes one. The production message cites design pipeline step 2, compilation of the faithful specialized interpreter before ordinary static checking.

Next: Read codegen-finished.json when present, then run python3 /workspaces/kprog-raw/aframe289/summarize.py once to record machine object bytes and the first source diagnostic. Restore the 14 saved candidates through 103882b595 in a new task worktree. At arm64_l_27f8 / line 35606, trace the captured table-field addresses through the helper: table offsets 16/24/32/40/48/56/64/72 feed capture offsets 88/64/72/16/24/80/96/104. Establish helper read/write and alias effects, then snapshot only proven read-only slot values at the helper boundary, or split non-observable table slots into individual storage. Keep mutable/escaping slots faithful. Apply that reduction to the retained typed module, emit B, measure rounded direct-call chains (512-byte limit), compare against the retained B using bsame.py, then vindex claim and one 16 GiB guest load only for reserved/different B. A retained or busy result gets no load. Land only on the named gain; retain all verdicts.

Raw evidence and drivers remain at /workspaces/kprog-raw/aframe289/. Compiler inputs/products remain under /var/tmp/kprog-tmp/aframe281/codegen-capture and /var/tmp/kprog-tmp/aframe289. The source task worktree is removed. Blocker: the constant-offset rewrite alone leaves captured aggregate storage; no named gain has been established.
