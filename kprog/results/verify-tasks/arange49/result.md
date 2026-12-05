# Result and continuation

The frame/value investigation produced an unlanded cursor-reuse candidate. No production change landed and no new B was loaded. Counts accepted/refused remain Tetragon 0/15 and Tracee 0/6. The other nineteen requests retain their verdicts.

Source commits in task worktree /var/tmp/kprog-worktrees/kprog-arange49:
- a752791fc9 restores the saved copy lowering.
- 944098e9ef is the first cursor edit on the adjacent pattern.
- 733559f345 restores that adjacent pattern and applies cursor reuse to the measured 64-bit loop at 0xb9c.
The final delta against a752791fc9 is 3 production lines added, 3 removed, and one freeze-open row. Patch copies for all three commits are under /workspaces/kprog-raw/arange49/source-commits/.

Before/after retained frame evidence is complete for both representatives: main 512 -> 616 bytes, helper 40 -> 32 bytes. The arange48 block-1877 lifetime witness maps to the new iterator at source loop 0xb9c. The cursor X11 is already initialized at 0xb94 and incremented at 0xba8; the removed header definition duplicates it with iterator * 8. All 256 possible unsigned eight-bit bounds produce equal original and candidate cursor/compare sequences. Generated C differs only by that assignment removal and the include path. This records the measured frame increase and a specific duplicated value; complete attribution of the other spills remains open.

Generation is still running at 2026-12-05T13:42:31Z. Parent PID 904399, driver PID 904401, request worker PIDs 904454 and 904455. Their opt-18 children are 904791 and 904790. Expected completion about 13:46Z, based on the preceding representatives taking 457 seconds; this is an estimate. No guest load is running. Keep the worktree while these workers use it.

Durable outputs: /workspaces/kprog-raw/arange49/cursor-gen/<request>/gen.json and trusted_arm64.bpf.o, completion marker cursor-exit.txt, log cursor-generate.log. Compiler intermediates: /var/tmp/kprog-tmp/arange49/cursor-gen/. The stopped preliminary generation is retained in diagnostic-gen/ and generate.log and has no verdict.

Exact next step: when cursor-exit.txt exists, run python3 /workspaces/kprog-raw/arange49/collect.py. It compares each object to the retained arange47 B with bsame.py and records direct frames and rounded call-chain sums in candidate-comparison.json. A same object keeps its retained refusal without a load. For a different object whose chain fits 512 bytes, construct the request context following kprog/results/verify-tasks/vindex2/README.md, claim through coordinator/tools/vindex.py, load only a newly claimed object once through the arm64 path used by /workspaces/kprog-raw/arange43/candidate-load.py, and add its verdict. Retained and claimed keys stop the load. Guest loads run outside generation's 6 GB limit.

If the frame remains above 512, start with the candidate's generated/trusted_arm64.bpf.before.mir and ordered.mir plus arange48/lifetimes.json and outside-frame-slots.json. Recompute the witness and trace the mixed-use spills and 32/224-byte aggregates to their original cells before further source changes. Do not load an above-bound chain. If the named representatives gain, land arange49 through wt.sh and address the remaining nineteen refused requests. If generation ends without a gain and analysis concludes, drop the worktree through wt.sh after retaining the source and frame evidence.
