# Finite equality-loop IR diagnosis

Source inspected: 6bd60f537aaea53a225d454707d751395e27a497.
Verification utility: c6db3ef927932077af2c9cbe7b9507c483d222f9.
Retained B generation: 81202ac6b77cfe80614f328f12850e6503ca19da, xscalar7.
This session generated a diagnostic frontend for post-13aOPX, applied the current IR shaping stage, and inspected its loop analysis. It generated zero candidate B objects and performed zero verifier loads. Production changes: zero lines.

| Application | Named requests | Before accepted | After retained accepted | New loads |
|---|---:|---:|---:|---:|
| tetragon | 14 | 0 | 0 | 0 |

inventory.tsv names the fourteen requests. The retained one-line checker summaries were read first and saved in /workspaces/kprog-raw/xscalar9/before-vlog.txt. They all refuse B31217, R2 type=scalar at map lookup, after 1143541 processed instructions, stack depth 472. The prior P/B evidence is retained in ../xscalar8/README.md and its erasure and equality excerpts.

The new evidence localizes why the finite-count relation is unavailable to an ordinary LLVM induction-variable pass. For post-13aOPX, P0x16d5's count is represented as a zero-extended ALU32 self move, a 64-bit shift by two, and addition of four. The current normalize_live_integer_identities stage replaces the following tied register identity with freeze of the entire affine expression. At P0x1d38, the comparison reads that frozen count and the induction value incremented by four. The branch at P0x1d3b exits on equality. affine-bound-excerpt.txt contains the actual instructions and analysis output.

After current shaping, LLVM sees the comparison bound %register_bits184 with ConstantRange full-set and all 64 KnownBits unknown. The induction side retains SCEV {4,+,4}. The exit belongs to a 1340-block loop; ScalarEvolution reports COULDNOTCOMPUTE for its exit count. Running the standard loop-simplify and loop(indvars) passes retains the equality test and the unknown exit count. This identifies the affine-bound representation as the next compiler obligation, rather than only loop layout.

A separate diagnostic attempt to run instcombine before those passes aborts with 'Instruction Combining did not reach a fixpoint after 1 iterations'. Its complete output is /workspaces/kprog-raw/xscalar9/combine.log. No production compiler option or invocation was changed.

Next step: add pass-4 IR shaping that preserves the finite affine bound across the register identity, with a proof covering the freeze/defined-input semantics. Then use the zero start, positive stride and aligned finite bound to represent the equality-loop termination faithfully. The ordered/countdown representation must follow those proved facts. Preserve the native flag values and every actual overlapping store. Start from kprog/verifier_shaping.py, kprog/x86/packet_bounds_ir.cpp:normalize_live_integer_identities, and affine-bound-excerpt.txt. Diagnostic recipes are /workspaces/kprog-raw/xscalar9/frontend.py, loops.cpp and shaped.sh. Rebuild diagnostic intermediates with those recipes after creating the next task worktree and adjusting its root. The large compiler intermediates from this session were removed.

After implementing the representation, generate all fourteen rows in /workspaces/kprog-raw/xscalar7/requests.tsv through the task worktree's kprog/verify/gen.py. Compare each B with xscalar7 using coordinator/tools/bsame.py and load only changed B once. Land on gain with nothing accepted among those requests lost. The 63 direct-store classification remains pending. No P-side cause is assigned by this diagnosis.

The task worktree was dropped without production changes. No new census ran. The reference census 20261203T1140Z remains bcc 24/25, cilium 57/64, katran 1/1, otel 12/14, tetragon 50/116, tracee 39/165, total 183/385; these are retained reference counts, not a census of the current master.
