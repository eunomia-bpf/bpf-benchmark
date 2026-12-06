aframe141: arm64 Tracee state-growth instruction evidence

Request: arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY.
Tracee named cohort before: 0 accepted / 1 refused; after: 0 accepted / 1 refused.
Other applications: zero generations and zero loads; application totals remain with the coordinator census.
Production commits: none. Initial capture handoff: 8cdc63c883 — Record retained arm64 Tracee diagnostic capture handoff.

B and verification source: eb40d686b97e3f6f4ee9e70d91d1d23be0d351fa.
The indexed refusal stays at B23925 / P0x2ef8, 16,777,217 processed instructions and a 440-byte frame, recorded by aframe139 and mapped in receipt 4a24dd4700. Index key: 5a8c9a5d1bcec3a549fed5d9bf6c6178c1954d8ce5dfd91e7110720c3089e59a. This task performed zero generations, zero ordinary verdict loads, zero index claims/additions and one permitted diagnostic capture.

The completed capture uses agenerr21's rotating level-6 full-buffer logging with capacity 1,073,741,823 bytes on spark1. The driver checks the retained B's full SHA-256 before starting the guest and preserves the existing map context, kernel and executable verify-b. Its preload changes syscall logging arguments only. The diagnostic identity confirms the exact retained object hash c71f3636529df4013e20ac2c0c881a363ac0ac98503749bc89caf94ccbed34a5. The diagnostic is separate from the indexed verdict.

The allocated buffer contains 659,542 instruction records across 12,622 B indices. It is a rotating captured buffer, not the complete chronological checker trace. The captured terminal statistics identify B23925 and 16,777,217 processed instructions against limit 16,777,216, max_states_per_insn 114, total_states 1,275,780, peak_states 14,687. Instruction-evidence.json records the exact statistics and histogram.

Measured state-growth site: B17957, B17958, B17959, B17960, B17962, B17963, B17964 and B17965 each have 1,930 visits. B17957/B17958 shift the tail offset left and right by 32 bits; sampled R9 values after B17958 are exactly 0, 2, 4, ..., 30. BTF maps the byte load to P0x2f34 (ldrb w8, [x8, w9, uxtw]) and byte store to P0x2f38 (strb w8, [x0, w9, uxtw]). The native tail dispatch tests residual bits at P0x2f28, P0x2f2c and P0x2f30. Repeated concrete tail-offset states are a measured state-growth site; this capture does not establish the site as the sole contributor to the processing limit.

The hottest 64-instruction ranges are B10240–B10303 (41,135 visits, P0x2e04 bpf_probe_read_user lowering), B17920–B17983 (36,422 visits), B17984–B18047 (26,478 visits) and B18048–B18111 (26,244 visits). The latter ranges cover tail dispatch/copy and its continuation. The B23901–B23949 stop neighborhood has 1,752 captured visits; B23925 has 66 visits. Analysis-summary.json maps the hottest ranges and native instructions; histogram.json retains up to 80 distinct sampled states for each selected instruction and the stop neighborhood.

Restored the saved four-file lowering chain in short-lived task worktree aframe141 to reconstruct source from the native proof. All 3,427 nonzero generated-C BTF locations match their reconstructed source statements. The 70 artificial line-zero locations receive no P attribution. B23925 maps to generated line 38234, P0x2ef8, ldr x9, [x2, #16]. Mapping-validation.json retains the check. The restored chain was saved and the worktree removed at /workspaces/kprog-raw/worktrees-saved/kprog-aframe141-20261206T041045Z. No candidate was committed or landed.

Raw archive: /workspaces/kprog-raw/aframe141/aframe141-diagnostic-result.tar.gz (68,560,202 bytes).
Full allocated capture: /workspaces/kprog-raw/aframe141/diagnostic/full-state.log.gz (68,398,892 bytes), gzip-compressed on Spark before upload. Raw-checksums.json records archive/capture SHA-256 identities. These files exceed the repository's 50 MB tracked-file limit and remain on persistent storage. The compact checker log, guest log, identity, histograms and instruction evidence are committed beside this receipt. All instruction counts are retained at /workspaces/kprog-raw/aframe141/instruction-counts.json; full B-to-P mapping is B-source-map.json there.

The Spark diagnostic guest completed and uploaded its result. Workspace analysis completed with analysis.rc = 0 and analysis.done present; the transfer server stopped. Initial PIDs were Spark driver 1834786, Workspace server 457766 and postprocessor 460541. No generation, guest, transfer or analysis output is pending.

Exact next step: create a fresh task worktree, restore the saved eb40d686b9 chain, and inspect arm64_copy_tail_entries in kprog/verifier_shaping.py against P0x2f28–P0x2f38 and the sampled R9 tail offsets in instruction-evidence.json. Implement the measured reduction of repeated native copy-tail remainder states, preserving exact byte outcomes and accesses within the one-helper layout. Keep the source program and checker unchanged. Add freeze-open evidence before production edits; generate only this still-refused request under a generation-only 6 GiB limit, compare against the retained eb40d686b9 B with bsame.py, claim each changed B and load it once, then land when the request gains.

Blocker: the retained B remains above the instruction-processing limit. This task completes the measured-cause endpoint; a semantics-preserving lowering reduction and acceptance remain outstanding.
