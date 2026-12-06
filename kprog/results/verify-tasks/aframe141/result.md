aframe141: retained arm64 Tracee state diagnostic

Request: arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY.
Tracee named cohort before: 0 accepted / 1 refused; after: 0 accepted / 1 refused.
Other applications: zero generation and zero load; application totals remain with the coordinator census.
Production commits: none. Receipt follows the retained aframe140 receipt 4a24dd4700.

B and verification source: eb40d686b97e3f6f4ee9e70d91d1d23be0d351fa.
Indexed refusal remains unchanged: B23925 / P0x2ef8, 16,777,217 processed instructions, 440-byte frame.
Index key: 5a8c9a5d1bcec3a549fed5d9bf6c6178c1954d8ce5dfd91e7110720c3089e59a.
Retained object: /workspaces/kprog-raw/aframe139/gen/arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY/trusted_arm64.bpf.o.
No new generation, ordinary verdict load, index claim or index addition was performed.

Started one permitted logging-only diagnostic using agenerr21's rotating level-6 full-buffer capture path on spark1, with a fresh diagnostic destination, guest name and port 19841. The existing aframe139 guest inputs and executable verify-b are reused. The driver checks B's full SHA-256 before starting the guest; the preload changes syscall logging arguments only. The capture retains the indexed refusal separately. The full allocated log is gzip-compressed and uploaded in aframe141-diagnostic-result.tar.gz.

Restored the four saved lowering files in task worktree aframe141 to reconstruct source from the current native proof. Source statement comparison matches all 3427 nonzero generated-C BTF locations; 70 artificial line-zero locations receive no P attribution. B23925 maps to generated line 38234, P0x2ef8, ldr x9, [x2, #16]. Adjacent native statements are cmp w10, #0x20 (P0x2ef4), str x9, [sp, #120] (P0x2efc), and b.cs 0x32e0 (P0x2f00). This mapping locates the stop and does not establish a state-growth cause.

The restored chain was saved and its worktree dropped at /workspaces/kprog-raw/worktrees-saved/kprog-aframe141-20261206T041045Z. No candidate was committed or landed. The reconstructed source is a compiler intermediate at /var/tmp/kprog-tmp/aframe141/post-TNNfTY.c; the full mapping is /workspaces/kprog-raw/aframe141/B-source-map.json.

Background jobs and expected output:
- spark1 diagnostic driver PID 1834786, directory /home/yunwei37/kprog-verify/aframe141-diagnostic. Guest PID is in guest.pid there; driver.pid and driver.log record the process. Relay request aframe141-1 completed with exit status 0. Status request aframe141-2 showed the driver active and no result yet.
- Workspace transfer server PID 457766, /workspaces/kprog-raw/aframe141/server.log, receiving aframe141-diagnostic-result.tar.gz on port 19841.
- Workspace postprocessor PID 460541, /workspaces/kprog-raw/aframe141/postprocess.log; it starts analysis when the uploaded archive is complete, writes histogram.json, instruction-counts.json, analysis-summary.json, analysis.rc and analysis.done, then stops the transfer server.
Expected completion window: 2026-12-06 04:15–04:25 UTC; completion is established by analysis.done, not by this estimate.

Exact next step: after analysis.done appears, read analysis-summary.json and histogram.json, inspect sampled register/stack states at the hottest B ranges and the B23901–B23949 stop neighborhood, and map their P instructions to the measured lowering operation. Commit the completed diagnostic identity and compact instruction evidence beside this receipt. If analysis.rc is nonzero or the archive has not arrived, inspect the Spark driver and Workspace postprocess logs without starting another diagnostic. Restore eb40d686b9's saved chain in a fresh task worktree only for the next measured semantics-preserving lowering change; generate under the generation-only 6 GiB limit, compare with bsame.py, claim each changed B and load it once, and land when this request gains.

Blocker: the diagnostic is still running; a measured instruction-visit cause and a production reduction remain outstanding. This session ends under the no-wait rule with collection and analysis continuing autonomously.
