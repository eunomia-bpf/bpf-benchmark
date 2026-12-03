# Result

Tetragon named requests: 0/14 before, 0/14 after. Tracee's 49 direct-store requests were classified from retained refusals. Production changes landed: none. Reduced candidate: 5a870e5aeba2a47b6f22a9b3066e4490f10dfc6b, saved as candidate.patch. Both worktrees were dropped with their patches preserved. No background job remains running.

Next step: create the next task worktree at current master with coordinator/wt.sh; apply candidate.patch, preserving any later master additions; build its private packet-bounds binary; generate the 14 rows of requests.tsv with that worktree's kprog/verify/gen.py. Compare each new B with gen-new-base and all completed variants under /workspaces/kprog-raw/xscalar10/ using coordinator/tools/bsame.py. Keep a retained verdict for equal B and load each changed B once. Land only with a gain and no named accepted request lost.

Start in kprog/x86/packet_bounds_ir.cpp at defined_integer_bits, normalize_live_integer_identities, expose_unsigned_caps and shape_finite_equality_loops, plus kprog/verifier_shaping.py:shape_program. Start evidence at current-master-vlog.tsv, refusal-excerpt.txt, P-helper.txt and /workspaces/kprog-raw/xscalar10/comparison-new-base.tsv. The full 14-program generation/load of this reduced candidate is pending; no P-side unsafe cause was established for these requests.
