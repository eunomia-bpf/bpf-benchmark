# arm64 Tetragon frame recomputation assessment

The named measured-cause step is complete. The Tetragon cohort retains 0/16 accepted requests before and after this task. Production source remains unchanged.

Generation used task-worktree master 3900b6a11c with packed tags from b5c33d8399 and recomputation from 210bee183d, plus diagnostic MIR capture. Both representative objects compare equal to the retained atetframe24 objects with bsame.py. Each frame is 680 bytes, rounded to 704 bytes; retained direct-live peaks are 644 bytes at B138986 for post-BZEDvA and 640 bytes at B179530 for post-JJoagQ.

The original recomputation recognizes 18 of 82 declared eight-byte cells and finds zero replaceable reads. The largest retained root/copy groups are mapped to original MIR cells in cause-evidence.json. Direct STW32/LDW32 accesses exclude reused eight-byte spill cells. Named references such as %stack.17..sroa.0 also fail the original direct-access pattern. Baseline cell identities and final offsets are in frame-map.json; its original_slot field accounts for LLVM renumbering.

The width-aware analysis recognizes 80 cells and finds 6,630 and 7,518 replaceable full-width reads. The complete-cell grouping still requires every read to have one common root: examples include BZEDvA cell 470 with 2,321 matching reads out of 2,467, and JJoagQ cell 464 with 2,321 out of 2,475. MIR block/instruction evidence is in mir-audit.json. These are static analysis counts.

The final local candidate recognizes direct partial accesses, invalidates relations at partial writes, normalizes named references, substitutes individual proven full-width reads, and includes partial reads in store liveness. It removes zero stores and zero cells. Both generated local candidate objects have 680-byte frames and differ from baseline according to bsame.py. Five focused checks cover distinct roots, root writes, mixed reads, partial reads and partial root writes. Initial local candidates exposed three dead-register annotations in post-BZEDvA; the final candidate updates those annotations and both LLVM compilations finish with exit status zero.

The local candidates were compiled from retained before-prologepilog MIR. Their lack of frame reduction ends this experiment before another full gen.py run. No candidate load was issued because each rounded frame exceeds 512 bytes. There are no new checker verdicts, no claims and no production landing. The other fourteen requests were not regenerated.

Raw output: /workspaces/kprog-raw/atetframe26/. Before-prologepilog MIR is preserved in mir/BZEDvA.mir.gz and mir/JJoagQ.mir.gz. candidate-full.patch records the experiment against its worktree base; the candidate is saved for analysis.
