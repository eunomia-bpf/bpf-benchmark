Numeric copy induction and full entry-state evidence

Candidate ad4842d55f41f66f04d36380806336b9316dd699 restores the c97390d3c7 candidate chain on master 56f51dbde5 and extends the exact numeric-iterator lowering to native-counter copies with reconstructed source intervals. The native P0x1135 counter previously used an explicit +8 do-loop in this arm. The candidate retains the source-address expression, ordered qword operations, full count, exit registers and defined comparison flags. Its production commit contains 3,606 additions and two deletions, including the inherited candidate chain; candidate-change.patch isolates this session's 48-line lowering diff. No production change has landed yet.

The existing copyhelper225 capture completed. This task read its summary and histogram and decoded full entry states from that same compressed log; it made no capture. The busiest three recorded backward-edge targets are:

| B | Visits | Native P | Differing registers in full entry states | Differing stack fields |
|---|---:|---|---|---|
| 107951 | 1702 | 0x1375, add r13,r10 | R2,R4,R7,R8,R9 | fp-16,-64,-80,-88,-96,-136,-288,-344,-360 |
| 103426 | 1277 | 0x1340..0x1355 iterator latch | No full entry-state line; instruction-local R1/R10 remain fp0 | Not printed at this head |
| 107948 | 1276 | 0x136b TEST / 0x136f JNE | R2,R4,R7,R9 | fp-16,-64,-80,-88,-96,-136,-288,-344,-360 |

The original instruction-local histogram reported R1/R2 changes at B107951 and B107948, and R10 changes at B103426. Its R10 text includes appended refs annotations; after removing those annotations, that printed frame-pointer value is constant. The full entry-state extraction records 851 states at B107951 and 425 at B107948. It records printed fields and does not independently infer checker liveness. At both rejoin points, fp-16 has 16 exact values, 2592 through 2712 in steps of eight. B11592 maps its stored value to __x86_native_copy_1135 + 8ULL. Other intervals and stack values vary too; head-evidence.json and full-entry-states.json retain those differences. B107951 is the full-count native addition, reached backward from B108669; reducing the full count to residual bits would change native semantics.

The unchanged c97390d3c7 verdict remains refused at B108665, with 16,777,217 processed instructions, checker frames 496+0 B and rounded chain 512 B. This is its earlier verdict. No new verdict exists at receipt time.

Validation: both edited Python sources compile. A generated differential harness passed 522,752 cases over counts 8..4095, four valid source residues, four memory-domain branches and eight overlapping/disjoint layouts; ordered memory, final counter/index and defined comparison flags agree. Driver Python and shell syntax checks passed. The shared verdict index contains no retained acceptance for either named request at generation start.

Generation and the comparison/index/load pipeline started at 2026-12-07T15:44:36Z, supervisor PID 1729826, from /var/tmp/kprog-worktrees/kprog-copyhelper226. One generation process runs on CPUs 8-19 under 6 GB. The load driver runs outside that limit, uses the worktree verification sources, compares with each request's c97390d3c7 object by bsame's printed word, records frames, leaves rounded chains above 512 B unloaded, and skips retained or busy claims. Every changed reserved object gets one stock-checker load. It records the verification source commit in loads/verify-source.txt. Logs and objects remain under /workspaces/kprog-raw/copyhelper226; compiler intermediates are under /var/tmp/kprog-tmp/copyhelper226.

Counts before -> recorded after: named x86 Tetragon 0/2 -> 0/2; copy/fill cohort 33/43 -> 33/43; x86 Tracee 7/8 -> 7/8. Candidate verdicts are pending. Retained accepted requests were not regenerated or loaded. No timing or paper work ran.

Exact next step: after PID 1729826 exits, read generation-v2.exit and pipeline-v2.exit, loads/load-decisions-*.json and loads/loads-*.results.json. Summarize each generated B's comparison, frame and indexed verdict without regenerating or reloading it. Land a named gain with wt.sh land copyhelper226; otherwise save/drop the candidate and retain its verdicts. Finish the receipt and remove consumed compiler intermediates. The worktree remains for this in-flight pipeline and must land or drop within its three-hour TTL. pipeline-state.json gives an estimated finish of 2026-12-07T16:00:00Z; that estimate is not observed completion. The full-state analysis has finished; only the generation/load pipeline remains active.
