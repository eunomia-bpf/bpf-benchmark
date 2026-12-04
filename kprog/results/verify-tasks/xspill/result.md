# xspill continuation result

Snapshot 2026-12-04T01:38:20.597182+00:00. Source worktree HEAD 5906dd48b07480d61ae8406d205ed9d607b1991f; production changes: 0. Worktree path /var/tmp/kprog-worktrees/kprog-xspill; present: True.

Commits from this continuation:
- 8bf07b2bc0c0187cbbf31984bb873c0ca9844e3a: allocated spill-value and originating-IR records for all ten pilots; input for xframe20 in spill-origins/README.md.
- d917786edbc7ff2250d9f954217dc6a7d5311d1e: selected x86 B, bsame comparisons, index queries, two first loads and their frame refusals.
- ed2137cf68d4f3224089b32730350d3e458443bf: distinguish retained-same comparison from shared-index reuse.
- 6b92c1dcbc293405d576d863f9d161192fb02df1: completed primary matrix and active generation handoff.
- 1dceb4e0a653cec5ee167dc2d7bed71f81f3ab55: incoming spill values traced through MIR predecessors, including the 0/1 endpoint families.

Named retained accepted requests before -> after:
- x86 Tetragon: 1/3 -> 1/3.
- x86 Tracee: 0/2 -> 0/2.
- arm64 Tracee: 1/5 -> 2/5.
The live named counts include concurrent accepted records in concurrent-retained-acceptances.json. post-RMTm3H was accepted in aframe32 with processed=36837 and stack=496; this continuation contributes 0 new acceptances. Application-wide counts remain the coordinator census's responsibility. Every historical acceptance remains attached to its B; this continuation lands 0 production changes.

The two new loads: post-EFJCpH list-burr B refused at B2, fp-640 size 8, processed 3; post-MtIuQx direct-llc B refused at B1, fp-656 size 8, processed 2. Their final maximum direct frame accesses are 808 and 968 bytes (default 848 and 1000). post-Gx6qG2's selected B kept its matching retained refusal. post-cFmuAG selected default B kept an indexed refusal. The verification source commit is 508fd438b146880fc4b7de0b44b8087745cb7257; hashes and branch/register evidence are in x86-selected/.

post-EFJCpH completed 8 primary and 3 supplemental measurements. post-JnVyYp completed 8/8 primary and 0/3 supplemental measurements. Its minimum primary MIR frame is 9224 bytes under no-licm, versus 13608 default. These are pre-packing MIR measurements; final B has its own result. The final selected-B journal is pending.

The spill origin receipt covers 11636 allocated spill bytes. The incoming-value trace resolves 472 post-Gx6qG2 bytes to 0/1 constant endpoint sets; its first-store literal 1 accounts for another 288 bytes. post-JnVyYp first-store literal 1 accounts for 1672 bytes. Candidate identities and later store histories remain in the receipt. x86 Tracee mask-result first-store families contribute 312/336 bytes for post-MtIuQx/post-cFmuAG. post-JnVyYp's largest first-store families are constants 1720, OR_rr_32 1248, AND_rr_32 1236, incoming values 1072 and AND_ri_32 1016. arm64 first-store unspecified-input loads occupy 40 bytes per pilot, with pointer-offset ADD families 40-176 bytes. Per-slot JSON retains IR candidates, operand definitions and machine lines; reused slots and ambiguous SSA matches are explicit.

Exact next step and files:
1. Read /workspaces/kprog-raw/xspill/default-x86.log and default.exit. The retained default post-JnVyYp generation is still owned by generate.sh/generate.py while it runs. Its spill-storage pass is PID 3207263 when present in processes.json. It has 1452 four-byte alignment-eight slots, or 726 pair passes.
2. Read probe-resumed.log, probe-extra.log and post-JnVyYp-extra-options.json. probe-extra.py continues its supplemental trials after the default generation publishes its record; compile-selected.py then materializes the selected B. Each completed row keeps its own measurement.
3. load-final.sh is already waiting for selection.done. It compares every selected B via bsame.py, queries vindex, loads a miss once, adds the verdict, and writes final-load.done plus final-verdicts.json/final-vlog.tsv. Inspect that journal before any further load. Request errors and first-load errors require their actual correction; retained B keep their verdict.
4. A B that meets the default-frame >512 size gate and gains acceptance permits the corresponding option change in kprog/verifier_shaping.py::frame_allocation, followed by generation from that source, comparison, one first load for each new B, production commit and wt.sh land xspill. Otherwise record the refusals and compiler errors, wait for this task's jobs to exit, then wt.sh drop xspill and commit the final receipt with csub/commit.sh. The generator and checker remain unchanged at this snapshot.
5. xframe20 starts its independent source-shape work from kprog/results/verify-tasks/xspill/spill-origins/README.md and per-request JSON; this task's source files remain in the existing xspill worktree.

Active root PIDs at the snapshot: default=3172068; probe-extra=3232412; selection=3239885; final-load=3315342. processes.json names every live descendant and its full command. Default post-JnVyYp completion time remains unknown because its current pair pass has no progress journal. Its supplemental options normally take about 4-5 minutes each; selected compilation and loading follow those records. The worktree TTL expires at 2026-12-04T02:41:49Z. Preserve its files while these PIDs are active, and hand off before that TTL.

The source P and checker are unchanged. No benchmark timing run occurred. Raw outputs, B, contexts and logs remain under /workspaces/kprog-raw/xspill/; compiler intermediates are under /var/tmp/kprog-tmp/xspill/.
