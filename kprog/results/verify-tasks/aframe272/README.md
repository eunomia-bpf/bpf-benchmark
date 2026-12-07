aframe272: measured single-helper partition and frame ordering committed; source generation running.

Named request: arm64_qemu_corpus_19700101_000002_713901-post-HZ4h1r.
Production candidate 8806970ff7: Group arm64 frame storage after the measured handler partition. Source changes: optional measured single-helper repartition and constant-projection capture rematerialization in kprog/arm64/trusted_specializer.py; static entry allocations grouped by their existing alignments in optimizer_region_impl.h. Tests: test_optimizer_region.py. Evidence: freeze-open.tsv. Design conformance: design.md pipeline step 2 specializes the faithful interpreter to P before ordinary static checking. Seventeen unlanded candidate commits, including the sixteen restored predecessors, are listed in candidate-commits.txt. Candidate source was clean when generation started.

Read aframe270 final outputs once: generation.rc=0, new-frames.rc=0, new-live.rc=0. Its generated B is from e2115a88eff4fb2556323a3fbf9c0735de95e5a3 with clean source_content 42c7b8dab27f580e44f7f5fbc7437120cab99085ffa2f135cfb4a07439d8f19c. Entry/helper frames 576/64 bytes, rounded chain 640 bytes. Entry live peak 240 bytes, nonrematerializable peak 216 bytes; resident objects 384 bytes. Final IR identity is retained at /workspaces/kprog-raw/aframe270/final-identity.json.

Retained-IR measurements (entry/helper bytes; rounded chain):
- predecessor: 576/64; 640.
- same-memory-version coalescing: 560/64; 640.
- late ordinary private reads: 576/64; 640; entry live peak 236 bytes. Exploration and its nine semantic fixtures are retained in exploratory-read-placement.patch; the final candidate contains the measured partition and frame placement.
- focused handler boundary allowance 64: 536/24; 576; entry/helper live peaks 228/96 bytes.
- boundary allowance 128: 568/64; 640.
- boundary allowance 192: 608/64; 672.
- partition moved to next live peak: 536/32; 576; the next entry witness is cond.false2329604.i.i.
- selected 64-byte boundary plus frame alignment ordering: 520/24; 576. This is the committed candidate's measured recipe.
- same ordered IR with diagnostic greedy allocation: 504/16; 544. Production retains basic allocation.

diagnostic-summary.json keeps thirteen measured stages. All are compiler diagnostics with the 65536-byte diagnostic compiler allowance; these runs emit no B and change no checker limit.

Measured cause: the selected region starts at do.body2918972.i.i, contains 189 IR instructions and has a 48-byte SSA boundary. Capture rematerialization reduces its capture to 32 bytes. The ordered entry has 358 resident bytes and 160 spill bytes, total frame-object bytes 518, final frame 520: two bytes are padding. Its peak is machine block 31481, IR cond.false2279031.i.i, MOV_ri at slot 3722096r; maximum nonrematerializable liveness is 208 bytes. The helper peak is machine block 33, cond.false2920780.i.i, MOV_ri at slot 5488r. residual-live-registers.json keeps definitions at these peaks; witness-ir.json keeps the predecessor peak's instruction indices. Moving only the next peak into the single helper exposes cond.false2329604.i.i. Resident storage includes fifteen 8-byte stack-pointer cells and an 88-byte tag array; their volatile accesses remain.

Validation: final-tests.rc=0; 95 fixture groups passed on the final candidate. The new frame-placement fixture compares 65536 native results at O0 and O2, checks the alignment order and retains all three volatile reads and writes. The earlier exploratory revision passed 103 groups, including nine read-placement groups; its results are retained separately.

Full generation pipeline PID 851090: /workspaces/kprog-raw/aframe272/generate.sh, worktree /var/tmp/kprog-worktrees/kprog-aframe272, source 8806970ff7. Final checks finished; generation runs on CPUs 8-19 with its own 6 GiB virtual-memory limit. Expected completion approximately 2026-12-07 01:43 UTC, not a guaranteed completion time. Expected output: generation.rc, generated/arm64_qemu_corpus_19700101_000002_713901-post-HZ4h1r/gen.json, final-identity.json, new-frames.log/rc, new-live.log/rc and pipeline.done. Compiler products: /var/tmp/kprog-tmp/aframe272. Raw outputs: /workspaces/kprog-raw/aframe272. The wrapper retains generated-final.bc. The worktree expires approximately 2026-12-07 04:17 UTC; land or save/drop it before expiry. The completed predecessor worktree was saved/dropped at /workspaces/kprog-raw/worktrees-saved/kprog-aframe270-20261207T012828Z. intermediate-cleanup.json records removed measured compiler products; logs and evidence remain.

bsame comparisons, vindex claims, checker loads and new checker verdicts: zero. The current index has eleven retained verdicts for this request, all refused. Its latest retained B is /workspaces/kprog-raw/aframe246/gen/arm64_qemu_corpus_19700101_000002_713901-post-HZ4h1r/trusted_arm64.bpf.o. Its recorded refusal remains with its source and B. No change landed.

Counts before -> after (carried forward; no census refresh): bcc 23/23 -> 23/23; cilium 28/28 -> 28/28; katran 1/1 -> 1/1; otel 6/13 -> 6/13; tetragon 66/115 -> 66/115; Tracee 140/169 -> 140/169; arm64 264/349 -> 264/349; named 0/1 -> 0/1.

Exact next step: once PID 851090 finishes, read generation.rc, named gen.json, final-identity.json and final frame/live outputs once, without regenerating. Confirm source 8806970ff7 and clean source identity. If all rounded chains fit 512 bytes, compare with the latest retained B using bsame.py; same keeps its verdict. For a different B, build its actual request context and run vindex claim; reserved exit 1 permits one 16 GiB Spark stock-checker load, retained exit 0 and busy exit 3 stop. Adapt aframe266 stage.py/load.py/server.py to this generated directory and a fresh run output, reading hostname -I for the current pod address. Add the actual verdict, summarize with vlog.py and land via wt.sh land aframe272 when the named request gains. If the source-generated chain remains above 512 bytes, measure its current peak and reduce storage at the measured coexisting handler peaks within the existing one-helper layout; the retained diagnostics show why replacing one selected peak with the next leaves a 576-byte chain. The diagnostic greedy result is 544 bytes and supplies a second measured allocation starting point.

Blocker: the measured candidate chain is still 576 bytes; source generation and its final measurements are running. No timing or paper work was started.
