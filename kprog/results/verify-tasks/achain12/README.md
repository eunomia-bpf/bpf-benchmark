# post-pG39bL source traversal bound

Named arm64 Tracee cohort: accepted 0/1 before and 0/1 after; refused 1/1 before and 1/1 after. Application-wide counts remain with the coordinator census. Zero B generated, zero verdict loads, zero diagnostic loads. The retained B at source and verification commit 4c50b016f411b645d4a35bb4912f275209cb5539 keeps its indexed refusal. Its SHA256 is 28ba2da1a6c1b0cf3d6ded6f089a82e6a17cbf474c617a8702b38493bfb179ae; the existing achain10 diagnostic recorded 16,777,217 processed instructions and stack depth 512 bytes.

## Instruction evidence

The native control-flow graph has a singleton strongly connected component at P0x2a38, with no self-edge. Each of the 20 native memory-read sites defining x14 is also outside a cycle. Condensing the graph and counting these sites gives a syntactic upper bound of 20 such reads on a path from entry. This is a finite control-flow expansion, rather than a data-terminated traversal loop or a numeric traversal induction variable. The native graph contains direct branches and no br or blr. Leaf-service calls return to the following instruction.

The retained B agrees at the measured sites: B19299, B19372 and B19373 each have a singleton component and no self-edge in the main section's control-flow graph. A local helper call is modeled as returning to its following instruction. B19372/B19373 map to P0x2a38 and cannot revisit themselves during a single entry execution. The existing diagnostic's repeated instruction records therefore reflect distinct abstract paths; their counts do not measure iterations of this source traversal stage. This finding does not identify the sole contributor to the processing limit.

P0xd50 compares w22 with 16384. P0xd58 branches to the completion path at P0x2ab4 when they differ; the equal path performs the fallback copy and then completes. No path from P0xd50 returns to P0x2a38. B8916-B8922 retain that comparison and branch.

P0x34d4 is a separate byte-copy loop. P0x34cc initializes x11 to zero; P0x34d0 forms w13-1; P0x34d4/P0x34d8 exit at that bound; P0x34dc/P0x34ec increment x11; P0x34f0 repeats only when the copied byte is nonzero. The reaching P0x2a98 masks w13 to 0..4095 and P0x34b8 exits on zero. This bounds the loop to at most 4094 byte reads. The eight-instruction loop component cannot reach the pointer hotspot again.

P0x3544 subtracts the copied component length from w22 after P0x3534 has selected lengths at least two. P0x3550 goes to P0x2a1c, then P0xd50. It is a buffer-offset update followed by completion, not traversal induction. B19875/B19876 retain the corresponding load and subtraction. P0x3554/P0x3558 instead forward x14 through x12 to the same completion path. Neither route can return to P0x2a38.

instruction-evidence.json retains the native instructions, branch successors, all 20 current-node load sites, return-reachability checks and CFG path bound. B-mapping.json retains the source mappings and B graph checks. trace_cfg.py and map_b.py reproduce them from the PVC's retained disassemblies, source reconstruction and object; they compile and load nothing.

## Completion and next step

The task worktree was created at 817f52eed1. All six ordered achain6 patches applied; whitespace checking passed. wt.sh drop achain12 saved the reconstructed diff at /workspaces/kprog-raw/worktrees-saved/kprog-achain12-20261205T141046Z/ and removed the worktree. Production changes: zero. The instruction-evidence endpoint is complete. No changed B exists for bsame or an index claim; the retained verdict remains attached to its original B and commit.

Next step: investigate predecessor-path state distinctions reaching B19299/B19372 in this finite expansion, using this receipt, /workspaces/kprog-raw/achain10/histogram.json and /workspaces/kprog-raw/achain11/spill-map.json. Start implementation analysis in kprog/verifier_shaping.py and kprog/arm64/arm64_sim_local_bpf.h with the six ordered achain6 patches restored in a new task worktree. Preserve native reads and branch results; any common numeric traversal representation needs an equivalence argument for the finite expanded stages. The task's proposed loop-head scalar treatment has no numeric traversal counter at the measured stage. The remaining blocker is a semantics-preserving reduction of the converging checker states, not an unbounded walk at P0x2a38. Any changed B still needs generation, comparison, one indexed load and a gain before landing.

No background generation, guest, load or analysis job remains. No expected finish time is pending.
