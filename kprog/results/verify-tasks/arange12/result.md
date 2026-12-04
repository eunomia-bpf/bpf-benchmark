# Next step

Reduce the auxiliary compiler frame at the first refusing stores: post-7Jk1zZ B140019, R10-608, and post-JJoagQ B141906, R10-616. Start from candidate.patch at base 38325a1ea1daea0c38496aeda2bebe5a313dc5bc, guard-evidence.json, records.json, verifier-summary.tsv and the two retained logs here. The corresponding P guards are 0x178 and 0x12c: LDR W8; CMP W8,#4; B.HI; widened ADD. The guard/address value equivalence checks passed; the frame stores remain compiler-side blockers.

Inspect kprog/verifier_shaping.py:Arm64RangeProvenance.append_compare_range and frame_allocation/reuse_frame_storage, and the new B under /workspaces/kprog-raw/arange11/gen-wide. Regenerate only after a compiler change; compare with bsame.py, consult and claim the shared index, then load each different B once. Keep every existing verdict.

The 14 equivalent Tetragon requests have their earlier canonical-same refusals recorded in records.json. The other range, pointer and copy-tail requests retain the instruction evidence and open classifications in programs.tsv. Continue their source-level proofs after the two representative frame stores. Copy-tail evidence is in copy-tail-evidence.json; no P-side refusal has been established.

Generation and both loads are complete. Both claims were durably recorded and released. The worktree save path is in worktree.txt. No generation or load is pending.
