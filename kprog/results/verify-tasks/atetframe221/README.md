Collected diagnostic window and epilogue instruction groups

Request post-JJoagQ (Tetragon), B generated at 372c25c62976baf7f0f410393dcb56bd6dd70219; verification source c65d03ba6587a59916d4e33853e8757c12664b10. Collected the already completed atetframe213 diagnostic archive, checked its source/object identity and verification-binary hash against the retained context, and stopped transfer server PID 393894 after collection. No generation, ordinary load, diagnostic load, claim, or indexed-verdict update was performed in this task.

B at 372c25c629 remains refused: 16,777,217 processed instructions, limit 16,777,216, final instruction B28630 at P0x1924, and reported stack depth 368 bytes. The shared index retains the single ordinary load under key 8f6e28b6e61398b4b6462d7df25bf2331d4d2446d2623126a441eaf7645cf33a. The additional diagnostic retains that verdict unchanged.

The returned full-state.log.gz expands to exactly the 1,073,741,823-byte capture capacity. It begins in the middle of a state record and ends with the processing-limit summary. The archived file contains the final rotating-buffer window, with 848,340 instruction records and 3,117 distinct B instruction indices. Full-run counters were never saved by the predecessor collector and cannot be recovered from this archive. The counts below cover that retained window only; they are not totals for the 16,777,217-instruction checker traversal.

BTF line information and the candidate's regenerated source map every retained instruction record into 81 source-operation groups. The source was rendered from the retained proof object with the saved 694faf93df / 372c25c629 chain; no new B was built. Grouped counts sum to the independent instruction histogram.

| Native instruction group | Retained instruction records | Largest visits to one B instruction |
| --- | ---: | ---: |
| P0x1928, SP release | 120,120 | 429 |
| P0x1900, map lookup | 91,377 | 429 |
| P0x190c, map lookup | 88,803 | 429 |
| P0x1918, paired restore x20/x19 | 75,708 | 429 |
| P0x1924, paired restore x30/x25 | 73,782 | 429 |
| P0x1920, paired restore x24/x23 | 69,498 | 429 |
| P0x191c, paired restore x22/x21 | 68,211 | 429 |
| P0x548, paired restore x30/x19 | 43,498 | 1,287 |

The P0x1918..P0x1928 epilogue accounts for 407,319 records (48.01% of the retained window). The preceding two map lookups account for 180,180 (21.24%). B75833..B75843 at P0x548 are among the most repeatedly visited instructions: 1,287 visits each for the retained load, tag-mask, and tag-dispatch operations. The paired-restore groups decode packed tags and select saved value/provenance paths. These observations locate repeated work in the window; they do not establish where full-run state growth originated. Instruction ordering in the source-group table is by summed retained visits. Observed B spans may include gaps and duplicated lowerings.

The requested complete-traversal ranking is blocked by the absent log prefix. No production transformation was selected from a purported full-run ranking. The task worktree restored the saved chain only to render source mappings, then was saved and dropped. Its saved diff is /workspaces/kprog-raw/worktrees-saved/kprog-atetframe221-20261206T223347Z. No production commit or landing occurred. The other fourteen Tetragon requests remain contingent on a named gain.

Counts accepted/total within this task: Tetragon 0/1 -> 0/1; BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tracee 0/0 -> 0/0.

Exact next step: implement one frame-neutral candidate for the measured P0x1918..P0x1928 epilogue group in a fresh task worktree on current master with the saved candidate chain, sharing repeated stack-index/tag decoding using registers or existing slots while preserving independent value reads, below-SP semantics, and variable cell 393. Run the focused restore/release/provenance tests, generate only post-JJoagQ under the generation memory limit, compare against the retained B with bsame.py, and honor the shared index before one changed-B load. Collect complete visit counters during that changed B's first diagnostic if a lossless collector has been validated; do not repeat the existing B's diagnostic to replace the archived window. Land only on the named gain, then continue the remaining refused Tetragon requests. No jobs remain running for this task.

Raw archive: /workspaces/kprog-raw/atetframe213/atetframe213-diagnostic-result.tar.gz. Extracted diagnostic files, source-group mapping, collector scripts, hashes, and evidence remain under /workspaces/kprog-raw/atetframe221/. The log remains compressed on persistent storage.
