Arm64 Tetragon post-BZEDvA: full-width bitfold spill reconstruction, 2026-12-06.

Candidate a54a211f7e: Reconstruct full-width bitfold spills from unchanged frame roots (not landed), based on master 8d801c298e. It retains the pair-tag, shifted-index and sibling-slot changes of 869259296d while preserving subsequent master changes. Production source: 199 additions, 20 deletions; freeze metadata: 4 additions; focused tests: 169 additions.

Named-cohort counts: Tetragon 0/1 -> 0/1; BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. Application totals remain with the coordinator census. B at 8d967d155b retains its recorded refusal at B159438/P0x1590. This session made zero claims and zero guest loads.

Completed predecessor step

atetframe173/generate.rc and pipeline.rc are both 0. B at 869259296d differs from B at e8d4f60e33 and has a 792-byte frame, reduced from 800 bytes. Its first access beyond 512 bytes is B2678/fp-520; its deepest access is B22437/fp-792. No guest load was made for this frame. The production change remains a candidate.

Measured cause and next change

Running LLVM prologepilog on the retained ordered MIR maps compacted cell 91/fp-792 to slot 529. Its store is in block 10782 and its reloads are in blocks 18331 and 20737. Cells 527/fp-776 and 528/fp-784 remain separate values. The before-MIR body matches atetframe172 exactly. The deepest value is ((native_stack_offset + 248) >> 5) XOR 5, combined by OR with its full-width negation.

The candidate recognizes that exact full-width XOR/negation/OR expression, traces its load/add/shift prefix to a compiler-private frame root, and applies the existing all-path unchanged-root proof. Each reload must have a dead physical temporary, proved with instruction liveness through CFG successors and back edges. The emitted operations retain the complete 64-bit value and wrapping arithmetic. The measured preview selects slot 529 -> root 457, offset 248, shift 5, XOR 5, with dead register 2. It also selects slot 526 -> root 457, offset 248, shift 3, XOR 9, with dead register 0. Existing slots 530-533 remain reconstructed. Sixteen focused tests pass, including execution comparisons of original and transformed instruction sequences on both reload paths for upper-bit and wrapping inputs. Root writes, a partial-width negation and lack of a dead register keep the original spill. Freeze metadata names the evidence; the candidate commit names the design sentence it follows.

Active generation

Pipeline/process group 244449, generator controller 244451, worker 244478. One generation runs on CPUs 8-19 under the generation-only 6 GiB limit, using the task worktree's gen.py at a54a211f7e. Estimated output window: 13:25-13:35Z. Outputs: /workspaces/kprog-raw/atetframe174/generate.rc, frame.json, comparison.txt and pipeline.rc. generate.sh generates only post-BZEDvA, compares against the most recent retained B from atetframe173 using bsame.py, then saves/drops the task worktree. No guest load is chained to the job. Worktree TTL remains under 3 hours.

Exact next step

Read the four pipeline outputs after process group 244449 exits. When generate.rc is 0, frame <=512 and comparison says different, prepare the documented request context and call vindex claim: reserved exit 1 permits one fresh Spark 16 GiB guest load; retained exit 0 and busy exit 3 stop without a load. Add any actual verdict with vindex add and summarize the log with vlog.py. On acceptance, restore candidate a54a211f7e in a fresh task worktree on current master and land with wt.sh land. On a frame above 512 bytes, map its new deepest cell and make the next proof-backed reconstruction/lifetime change; slots 527-528 are the remaining measured bitfold values. On refusal, map its first instruction to P and make only the next measured change. On generation failure, correct that exact error. Retain every earlier B and verdict.

Blocker: generation is active; the candidate has no new frame result or guest verdict yet. Continue from its outputs without repeating completed predecessor generation, comparison or loads.
