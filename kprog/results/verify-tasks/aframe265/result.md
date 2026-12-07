aframe265: storage sequence integrated; candidate saved, no landing.

Saved source commits:
e14e7fc483 Integrate typed arm64 region storage sequence
992a82352a Match the two measured capture repacking stages
bfcce1a095 Preserve optional region layout and compiler source identity
bc64e1d3ca Validate optional region arguments and unchanged module code

Final candidate bc64e1d3ca has 1374 production additions / 50 deletions, 1075 fixture additions and five freeze-evidence additions relative to master snapshot 79593e93ae. It restores the earlier chain, places the measured storage recipe after memory typing, and uses Basic allocation/direct object emission for extracted regions. An absent focused boundary preserves canonical module code; the implementation header enters the existing generation source manifest.

All 82 fixtures x 65536 inputs pass at O0/O2. The additional optional-boundary check passes with explicit size 32 and unchanged canonical IR (ModuleID excluded). The earlier byte-equality assertion observed serialization differences; canonical IR contains no code difference. The candidate is saved under /workspaces/kprog-raw/worktrees-saved/kprog-aframe265-20261207T000940Z and its worktree is removed.

First completed generation attempt: post-5VMIVk at bfcce1a095, generation error after 100.9 s; Clang driver 1, frontend 134, allocation failure under 6291456 KiB. Native linking and preprocessing completed. The first allocation site is llvm::Value::setMetadata, called by CodeGenFunction::EmitStoreOfScalar while producing unoptimized LLVM bitcode. The completed output contains no B, frame, canonical BTF, checker instruction or checker verdict. The earlier 472/24 B frames and rounded 512 B chain remain aframe263 measurements; full generation has not reproduced them. Two interrupted setup attempts produced no B and no verdict.

Zero bsame comparisons, index claims, guest loads or new verdicts. No production landing. The exact-request index scan found zero records for the 20 manifest requests (13 tracee, seven otel); the remaining 19 were not generated after the first failed.

Counts before -> after (inherited census, no refresh): bcc 23/23 -> 23/23; cilium 28/28 -> 28/28; katran 1/1 -> 1/1; otel 6/13 -> 6/13; tetragon 66/115 -> 66/115; tracee 140/169 -> 140/169; total 264/349 -> 264/349.

No background jobs remain. Blocker: fresh frontend generation exhausts the specified address-space bound before the integrated recipe runs.

Exact next step: Restore saved candidate bc64e1d3ca in a fresh task worktree. Reduce Clang frontend metadata memory under the 6291456 KiB generation limit, preserving full BTF; frontend-failure.json identifies Value::setMetadata called by EmitStoreOfScalar while emitting unoptimized bitcode. Generate changed post-5VMIVk with that worktree gen.py. On a complete B, measure every 32-byte-rounded call chain, verify canonical BTF, compare its retained B with bsame.py, claim and load only a reserved changed B once in a 16 GiB Spark guest, and add the verdict. Land on a named gain, then continue the remaining 19 manifest requests. The integrated region sequence has not yet reached a backend measurement in full generation.
