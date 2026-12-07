vfhist13: native interval traced; local spill candidate matches retained B; cross-block candidate running.

Unlanded production commits:
- 6af2ef55b4 — Place disjoint helper cells in packed frame tail padding. Restores saved 96dc97bca4 onto master d68ae851ef, 385 insertions across compiler code and freeze records.
- cead643096 — Rematerialize exact 32-bit private spill constants. 10 insertions, 4 deletions across compiler code and freeze record.
- 36c3756a89 — Carry exact word spill recipes across predecessor blocks. 53 compiler insertions.
Zero production changes landed in this session.

Native interval evidence: config_map relocation 0xc1 feeds the lookup at 0xcd. Its nonnull continuation at 0xdb copies the result to r13. P saves r13 to [rsp+0x30] at 0x29a and restores it at 0x19be, 0x1b52 and 0x1b75. CFG origin propagation through those saves/reloads gives 0xdb as the sole origin reaching 0x142f; its sole predecessor is 0x357. The native map-relative offset before add is [0,0], and 0x1432 add 16 gives [16,16]. P establishes a finite interval here.

B at 96dc97bca4 retains its recorded refusal: B7773, processed 586, main/helper frames 512/16 B. B878 writes MAP_VALUE tag 6 to fp-132. B7766 reloads it as scalar [0,2^32-1], B7768 narrows to [0,255], and B7770 permits STACK tag 4. B7772 reloads the unrelated scalar from fp-432; that scalar was loaded through kprog_unspecified_input and spilled at B46. The observed failure is lost constant type information, not a native config_map offset without a finite bound. native-interval.json and native-evidence.txt record the instructions.

The first compiler change extends exact recipe rematerialization to equal-width nonvolatile 32-bit private spill webs. Generation at cead643096 completed in 250.8 seconds. bsame reports same executable B as 96dc97bca4 (digest 3c264ed515e0911d1c4dfe3a3480cbd52b000b740c7fd413e330b56ed65caaf7). vindex lookup exit 0 retains refusal from vfhist11; zero claims and zero loads. The existing log was summarized with vlog. No recorded B was reloaded. Frame selection records 528/16 B for scalarized tags and 512/16 B for the selected copy-tag storage variant. These records remain alongside the retained verdict.

The follow-up change follows physical reaching definitions through copies and predecessor blocks before a 32-bit private spill. It requires one identical constant at every reaching definition, preserves undefined inputs and differing joins, and handles loops with an iterative worklist. Call and overlapping-register definitions end a recipe. Volatile accesses and mixed-width webs remain intact. Fifteen new checks cover local constants/copies, register clobbers, volatile accesses, width mismatch, equal/differing joins, predecessor copies, call clobbers, and loop inputs; prior frame checks also pass. No source checks or refusals are inserted. Both commit messages cite kprog/docs/design.md:429.

Counts before -> after, retained historical application counts without a census:
- Named Tracee post-x5cCW4: 0/1 -> 0/1.
- Tracee: 75/95 -> 75/95.
- Tetragon: 18/38 -> 18/38.
- OTel: 6/6 -> 6/6.
- Total: 99/139 -> 99/139.
The second candidate has no verdict at receipt time.

Background: round2 driver PID 1075189; generation PID 1075190. Driver /workspaces/kprog-raw/vfhist13/round2/driver.sh generates from task worktree commit 36c3756a89 with a 6 GB limit on generation only and CPUs 8-19. It compares against B at cead643096 with bsame, then uses vindex claim: retained/busy/same stop before loading; reserved permits one load and add. Guest loads run outside the generation memory limit. Expected completion near 03:52 UTC on 2026-12-07. Outputs under /workspaces/kprog-raw/vfhist13/round2/: gen/, generate.log, driver.log, candidate-comparisons.json, candidate-completion.json, candidate-context.json, candidate-claim.json, candidate-add.json, candidate-vlog.txt and guest-001/. A new guest result records the verification source commit. No first load has started at receipt time.

Exact next step: read round2/candidate-completion.json and its comparison/verdict. On a named-request gain, run bash /workspaces/.agent-state/kprog-lanes/coordinator/wt.sh land vfhist13, record the landed hashes and indexed verdict, then remove compiler intermediates. On refusal, map its first instruction and frame; save/drop the worktree after retaining the candidate and all evidence. If same, keep the indexed refusal with zero reload. If busy, preserve the reservation owner in the receipt. Worktree /var/tmp/kprog-worktrees/kprog-vfhist13 was created near 03:30 UTC and must be removed before 06:30 UTC. Scratch /var/tmp/kprog-tmp/vfhist13 is needed by the running generation and is retained until it ends. No external dependency blocks the work; no background process from round1 remains.
