vfhist14: cross-block spill candidate refused; measured cause recorded.

Production candidates, saved and unlanded:
- 6af2ef55b4 — Place disjoint helper cells in packed frame tail padding.
- cead643096 — Rematerialize exact 32-bit private spill constants.
- 36c3756a89 — Carry exact word spill recipes across predecessor blocks.
No new production change, generation, claim or load in this continuation.

Read the completed round2 result once. B generated and loaded with source
36c3756a89ce57b24cb4f71c925563323c1d949d differs from B at cead643096
according to the retained executable comparison. Its single load reserved
claim exit 1, recorded refusal and completed add exit 0 on 2026-12-07 at
03:50:38 UTC. Indexed key c52de66e6d2d8719d4bdde041c15402824380939c21c8df5c13a67de6f83bc74.
The first refusal remains B7773, processed 586, beside B7773 / 586 at
96dc97bca4. Selected main/helper frames remain 512 / 16 B; the checker
reported stack depth 512+0 before reaching a helper call.

Instruction evidence: B878 writes known tag 6 through a 32-bit store to
fp-132. B7766 reloads that tag with interval [0, 2^32-1]; B7768 masks it
to [0,255]. B7770 therefore retains the STACK tag 4 continuation. B7772
loads the unrelated scalar from fp-432, originally initialized through
kprog_unspecified_input and spilled at B46. B7773 adds it to a config_map
pointer without a finite lower bound. The generated source maps this
instruction sequence to P 0x1432 (add rax,16), after P 0x142f (mov rax,r13).
Native r13 comes from the nonnull config_map lookup at P 0xdb, with offset
[0,0] before the add and [16,16] afterward. The evidence does not assign
that native bound to the unrelated fp-432 input.

Measured reason the constant recipe cannot remove this spill: before MIR
packing, bb.140 stores $w6 in private slot 534. A backward walk visits 209
states and reaches immediate tag definitions 0 and 6, copies and reloads
of slot 534 across loops. A global single-constant replacement changes
semantics. spill-origin.json retains every stopping definition. On the
recorded checker path the constant 6 becomes unknown at the word spill.

Counts before -> after (historical application totals, no census refresh):
- Named Tracee post-x5cCW4: 0/1 -> 0/1.
- Tracee: 75/95 -> 75/95; Tetragon: 18/38 -> 18/38.
- OTel: 6/6 -> 6/6; total: 99/139 -> 99/139.

Exact next step: in a new task worktree restore the saved candidate chain,
then preserve the tag's per-path scalar precision across the measured
slot-534 word spill and reload. Evaluate full-width private tag spills
with proven zero extension and frame reuse; retain differing tags and all
native intervals, with main frame at most 512 B. Generate post-x5cCW4,
compare with the retained 36c3756a89 B, claim only a changed B and load
it once. Land only on a named-request gain. The semantic implementation
is the remaining work; no external blocker or background job remains.

The completed vfhist13 worktree was saved and dropped at 04:01 UTC:
/workspaces/kprog-raw/worktrees-saved/kprog-vfhist13-20261207T040113Z/.
Raw logs, retained objects and evidence remain under vfhist13 and vfhist14.
Compiler scratch /var/tmp/kprog-tmp/vfhist13 is removed after analysis.
