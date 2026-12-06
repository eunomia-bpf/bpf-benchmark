Arm64 Tetragon post-BZEDvA: full-width sibling spill reconstruction, 2026-12-06.

Candidate 869259296d: Reconstruct full-width spill values from an unchanged sibling slot (not landed). It retains the pair-tag and shifted-index source from e8d4f60e33, applied to current master c53ca5d792 with its subsequent shaping changes preserved.

Named-cohort counts: Tetragon 0/1 -> 0/1; BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. Application totals remain with the coordinator census. B at 8d967d155b keeps its recorded refusal at B159438/P0x1590. This session has made zero claims and zero guest loads.

Completed predecessor generation

atetframe172/generate.rc and pipeline.rc are both 0. B at e8d4f60e33 differs from B at f05859694d in the executable relocation comparison and has an 800-byte frame. Its first access beyond 512 bytes is B2678/fp-520; its deepest access is B22902/fp-800. No guest load was made for the 800-byte frame. The artifacts record reconstructed slots 531, 532 and 533.

Remaining slot evidence

Running LLVM's prologepilog pass on the retained ordered MIR maps final compacted slot 92 to original colored slot 530 at fp-800. The before-MIR body hashes for atetframe171 and atetframe172 match exactly, validating reuse of the earlier greedy virtual-value mapping. Remaining full-width slots are 527/fp-776, 528/fp-784, 529/fp-792 and 530/fp-800. The first three retain shifted-index XOR/negation/OR expressions at source line 4826. Slot 530 has one store in block 10874 and reloads in blocks 18372 and 20778; the greedy value is %396259, originating from the native stack address and two additions. Its block-local sequence stores r9+250 in slot 530 and r9+249 in slot 522. The CFG traversal reaches both reloads with the selected slot-522 store executed and unchanged. Later writes to slot 522 remain outside both reload paths. The complete scalar is retained, including its upper bits.

Candidate and validation

The reconstruction pass recognizes sibling full-width stores from the same block-local register value plus constants. It keeps the existing path proof, uses the selected sibling store as its anchor, and rejects a branch between stores, a mismatched value, a partial register write or a root write before a reload. At each affected reload it emits the existing root load plus the exact constant difference. Calls and inline assembly bound the local value trace. Nine focused reconstruction tests and two pair-tag tests pass. Applying the pass to the retained measured MIR selects slot 530 -> slot 522 + 1 together with slots 531, 532 and 533. freeze-open.tsv names the measured evidence, and the candidate commit names the design sentence it follows.

Active generation

Process group/pipeline 227617, generator controller 227618, worker 227677. One generation runs on CPUs 8-19 under the generation-only 6 GiB limit, using the task worktree's gen.py at 869259296d. Expected finish around 13:05-13:10Z. Outputs: /workspaces/kprog-raw/atetframe173/generate.rc, frame.json, comparison.txt and pipeline.rc. generate.sh generates only post-BZEDvA, compares against the most recent retained B from atetframe172 using bsame.py, then saves/drops the task worktree. No load is chained to this job. Worktree TTL is under 3 hours.

Exact next step

When pipeline 227617 exits, read generate.rc, frame.json, comparison.txt and pipeline.rc. If the frame is at most 512 bytes and B differs, prepare its request context and run vindex claim: reserved exit 1 permits one fresh Spark 16 GiB guest load; retained exit 0 and busy exit 3 stop without a load. Record the actual load with vindex add and summarize its log with vlog.py. Restore candidate 869259296d in a fresh task worktree and land only on a named acceptance. If frame >512 bytes, map the new deepest cell; the next measured full-width expressions are slots 527-529, with greedy values %396232, %396244 and %396248 retained in remaining-slots.json. Preserve their values while reducing their lifetimes, regenerate, and compare before any load. On a generation error, correct that exact failure. No semantic refusal is changed or withdrawn.

Blocker: generation remains active; no guest verdict or landing is yet available for candidate 869259296d. The next session starts from these output files, without repeating completed predecessor generation or its comparison.
