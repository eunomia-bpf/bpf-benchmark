# aframe62 stack-frame and checker verdict

Tracee named cohort before and after: 0 accepted / 1 refused. Application-wide counts were not refreshed. No other application was generated or loaded.

Candidate e4645037c6f73bddcf9b1fcfe20c0f2282d1f901, generated in aframe61, differs from de81954621 according to bsame.py. Its maximum explicit stack offset is 512 bytes, with zero explicit accesses below -512; the previous object measured 600 bytes and 2201 accesses below -512. The complete comparison and frame measurements are retained alongside the earlier receipt.

One stock-checker load on Spark1 refused B at e4645037c6: B26363, 16777217 processed instructions (limit 16777216), 751637 total states, 14782 peak states, stack 512+16. B digest 35572baf08d1d9c3b1d0a52440d584dd8e4dd847c6a30979c030b96aafa03935. The source content is identical to generation-start commit 8b71334ca6, as aframe61 gen.json records. vindex claim permitted this first load; vindex add durably recorded the refusal and released the claim. Earlier B/verdict associations remain recorded. Verify-tool commit c65d03ba6587a59916d4e33853e8757c12664b10; loader and kernel identities are in manifest.json and spark-identity.json.

The instruction maps to generated source line 73274, native 0x3198 (byte load). The loop tests the byte at 0x319c, stores it at 0x31a0, moves its index at 0x31a4 and branches on the saved flags at 0x31a8. Source-map reconstruction used the retained proof object and emitted C only; it generated no additional B. See refusing-loop-site.txt and native-loop.txt. The checker log is retained in compressed form.

Raw artifacts: /workspaces/kprog-raw/aframe62/; bytecode: /workspaces/kprog-raw/aframe61/gen-packed/arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY/trusted_arm64.bpf.o. The first transfer was truncated before a checker invocation. The corrected archive had matching Workspace/local/Spark1 SHA256 30d86246c0e24955559ec94653aace7eeca863281ce9364dd1b6d93a03e39ef2. The completed batch ran once. Spark1 driver.rc is 0; no task guest or generation remains running.

No production lines changed or landed in this session. Existing worktree /var/tmp/kprog-worktrees/kprog-aframe58 remains at e4645037c6; wt task name aframe58. Candidate acceptance remains the landing condition.
