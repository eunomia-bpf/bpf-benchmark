# post-TNNfTY arm64 copy-bound continuation

Scope: one Tracee request, post-TNNfTY. Cohort counts before and after: accepted 0/1 to 0/1; refused 1/1 to 1/1. The new candidate has no checker verdict yet. Other applications were outside this cohort.

B at 6cf679d782 was generated successfully, differed from aframe81 according to bsame.py, and received one stock-checker load on Spark1 (batch-012). The retained result is refused at B19465 after 435751 processed instructions, stack depth 432+0. The refusing instruction reads a packed tag word with variable offset from stack R0. The verdict was added to vindex under key aae1345a4bbe2505f173f084f0e40068d77ea68712f8bbee7f82420f142f7ea5. This session recovered that existing load and performed zero additional loads.

Native evidence establishes a 400-byte frame, the source array at SP+104, and a length selected at most 32 bytes before the spill at SP+232. Copy positions are at most 24; the final read ends at SP+136. The emitted copy-position clamp retains only the later length bound of 4095 in the observed checker path. Layout analysis tracks the low-word length store and reload through auxiliary cell 26 (slot 29). These are static lowering facts; they do not establish candidate acceptance.

Candidate 1dee51e029dd3702e8fcffb809c9dd68eec381f5 removes the compile-time-constant condition from the auxiliary scalar32 store. Complete aligned low-word stores continue through the existing selected-slot dispatch, preserve the complete low 32 bits, and keep partial-store invalidation. Architectural memory bytes are unchanged. This follows the design's faithful simulator specialized to P and checked by the stock checker. The focused runtime-index check passed 128 index/width cases. Production delta: one changed header line; metadata: one freeze-open row. No new source tests were added.

The candidate remains committed only in /var/tmp/kprog-worktrees/kprog-aframe82, task name aframe82. The inherited chain and candidate have not landed. The worktree was created at 13:43 UTC and its three-hour expiry is 16:43 UTC. Generation runs with a 6 GB limit applied only to gen.py. The checker runner used kprog/verify source at c65d03ba6587a59916d4e33853e8757c12664b10; verify-b identity is recorded in context.json.

Evidence: bound-verdict.json, bound-checker.log.gz, bound-guest.log, instruction-evidence.json, layout-evidence.txt, bsame-bound.txt, context.json, and scalar32-runtime-check.txt. Persistent raw output: /workspaces/kprog-raw/aframe82/.
