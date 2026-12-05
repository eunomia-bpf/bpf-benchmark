Copy/fill selected-value lifetime, round 90

Candidate 9ad1a603788cdec2839925ddf5695c28fbfa4b31 retains a 528-byte frame. Both named requests have a refusal at this candidate. Production was not landed. The twelve-commit candidate chain is saved at /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper89-20261205T232534Z; candidate-commits.txt lists the hashes. The task worktree was saved and removed at 2026-12-05T23:25:34Z.

Both generated objects differ from their retained round87 objects. post-fg2gAp reserved its first indexed load and was refused at B128664 after 212,203 processed instructions. post-vGBOlO reused that indexed refusal, with zero additional loads. Both share bytecode digest 91a22a1162ca042a41b477eb18343e2ad76435ff41b2aa9695cd18a4b740ba4c. Generation and verification source commit: 9ad1a603788cdec2839925ddf5695c28fbfa4b31. This session performed zero generations and zero loads. The earlier B at 64977c9e3f keeps its recorded refusal at B128618 after 212,173 processed instructions.

The removed early selection snapshot leaves P0x1330 at 62 live cells. At P0x43a9, block 190812 stores R9 into stack.356 and raises live storage from 63 to 64 cells. At P0x458b, block 194180 stores R6 into stack.358 and raises it from 64 to 65. At P0x4752, block 197547 stores R8 into stack.357 and raises it from 64 to 65. No incoming live cell ends in these blocks. The same 65-cell live-out set at the latter two sites is stack.0, stack.275 through stack.312, stack.314, stack.318, stack.319, stack.323, stack.328, stack.337, stack.340, stack.344 through stack.350, stack.352 through stack.362, and stack.367. The global live-in maximum is also 65 cells at blocks 194172 through 194176; storage allocation uses 66 colors and the compiled frame remains 528 bytes. instruction-evidence.json records the complete live sets, instructions and successors for each site. These cells, beyond the earlier snapshot removal, determine the remaining frame issue.

Inherited application and cohort acceptance counts remain:

| Application/cohort | Before | After |
| --- | --- | --- |
| Named x86 Tetragon | 0/2 | 0/2 |
| copy/fill cohort | 33/43 | 33/43 |
| x86 Tracee | 7/8 | 7/8 |
| x86 Tetragon | 0/2 | 0/2 |
| arm64 Tracee | 26/31 | 26/31 |
| arm64 Tetragon | 0/2 | 0/2 |

Exact next step: restore the saved twelve-commit chain in the next task worktree; trace the reaching definitions and last uses of stack.358 at P0x458b and stack.357 at P0x4752, alongside the shared 65-cell live set. Reduce their overlapping lifetimes through source-equivalent reconstruction or storage reuse, then generate only the changed named requests, compare with these retained objects and load only a newly reserved changed object once. The current objects and indexed refusals remain retained. Compiler intermediates under /var/tmp/kprog-tmp/copyhelper89 were removed after evidence extraction. All generation metadata, logs, objects and measurements remain under /workspaces/kprog-raw/copyhelper89/; this receipt's extracted evidence is under /workspaces/kprog-raw/copyhelper90/.

No background jobs remain from the predecessor. Blocker: the measured 528-byte frame; no external dependency blocks the next compiler step.
