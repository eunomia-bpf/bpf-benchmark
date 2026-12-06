aframe135: retained arm64 copy-tail state capture

Request: arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY (Tracee).
Tracee named cohort: before 0 accepted / 1 refused; after 0 accepted / 1 refused.
Other applications: zero generations, ordinary loads and diagnostic captures. Application totals remain with the coordinator census.

Retained B source and verification-code commit: c3553ab38683dfb328a77fff09b16fc93d55c50a.
Retained refusal: 16,777,217 processed instructions, frame 440 bytes, stop B24753 / P0x3314.
Retained index key: e2ce8eaf7423970ea49aa424a3254d9f136ed46db35b4f80648fdee1eb66798f.
B SHA256: 4d616d1c1c1337c982c703f448c518a78251ec1db41d77a8b2f07983830ff14b.

Prepared and launched the single permitted processing-limit diagnostic with the agenerr21 state logger. The transfer archive matches the retained object byte for byte. Its verify-b entry has mode 0755; the driver also sets the executable bit before starting the guest. A fresh Spark destination, guest name and HTTP port keep this capture distinct. The diagnostic keeps the indexed refusal unchanged. This session generated zero objects and performed zero ordinary checker loads.

Validated the retained object's BTF source mapping against the compressed generated source. B24753 is a move-immediate-zero in the expansion of P0x3314, the halfword load into w10. This expansion uses a 40-byte displacement. The generated source contains 133 P0x3314 instruction markers. These are static instruction facts; repeated-state counts depend on the pending capture.
The prepared analyzer extracts the rotating state log, counts visits per B, samples differing register and stack values, and maps the leading instructions and ranges to P. Evidence: capture-input-identity.json and stop-instruction-evidence.json. Raw mapping: /workspaces/kprog-raw/aframe135/B-source-map.json.

Current master already contains most of the saved lowering chain. The saved candidate differs in coordinate-tag materialization, saved-scalar normalization and fused-read coverage. The three-hunk restoration patch is retained at /workspaces/kprog-raw/aframe135/restore.patch. The task worktree was created and dropped without production edits; saved metadata: /workspaces/kprog-raw/worktrees-saved/kprog-aframe135-20261206T020325Z. Production commits: none.

Running job: Spark1 diagnostic driver PID 1812372, /home/yunwei37/kprog-verify/aframe135-capture/diagnose.py; driver log driver.log, guest log guest.log, state log full-state.log, compressed state log full-state.log.gz. Workspace upload server PID 274764, port 19735, script /workspaces/kprog-raw/aframe135/server.py. The capture was started at approximately 2026-12-06T02:01Z; expected completion is approximately 02:10Z, subject to guest completion and upload. Relay status request aframe135-2 returned exit 0: the driver had created guest.pid and guest.log, with no completion marker or uploaded archive yet.
Expected upload: /workspaces/kprog-raw/aframe135/aframe135-diagnostic-result.tar.gz. The server accepts one upload and preserves it. The server currently performs no automatic postprocessing.

Exact next step: read relay res/aframe135-2.out or Spark driver.log. Once the archive exists, run python3 /workspaces/kprog-raw/aframe135/analyze.py < /dev/null, inspect histogram.json, and record the leading B/P ranges and differing state intervals. Keep the retained refusal. If the diagnostic has failed before making a checker call, correct the driver; establish from guest.log whether a checker call occurred before considering any retry. Then restore the necessary saved chain in a fresh task worktree, make the lowering change supported by the measured repeated states, generate only post-TNNfTY, compare with the retained object using bsame.py, and use the shared claim protocol for each changed B's one ordinary load. Land only when the named request gains; otherwise retain its new verdict and save/drop the candidate. Stop the owned upload server after successful upload. Run no timing measurements.

Blocker at handoff: the diagnostic is running and the instruction histogram is not yet available. The session ends under COMMON.md's no-waiting rule.

Initial receipt commit: 5bcd45f72db749e7f2f5cd87ae8c9ba8d997e46e — Record arm64 copy-tail diagnostic launch and instruction mapping.
