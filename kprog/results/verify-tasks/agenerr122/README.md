agenerr122: retained diagnostic coverage and repeated-state instruction groups

Counts: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. Other applications are outside this task. No production change landed, and no B was generated or loaded.

Collected and analyzed the existing agenerr121 diagnostic once. The archive is /workspaces/kprog-raw/agenerr121/agenerr121-diagnostic-result.tar.gz, SHA256 8504712717cb2f513aa8a1a9bc0d0652f2d9965c73e51e83562da49ccd2613b2. Its source and verification commit are 5a67c1f398906cf199b988526b59f1ca42eabcc8. The B SHA256 is e9ed73f44b5d131bbbbadacb1eb8c969e4d33a77ce4d63f03ed1d5f973863871. The retained index lookup reports refused under agenerr120. The original first verdict remains refused at 16,777,217 processed instructions, first stop B31566 / P0x34b8, frame 360 B. No new index claim or verdict was added.

Coverage: the captured circular log occupies all 1,073,741,823 bytes of its configured buffer. It starts mid-state and ends with the processing-limit summary. It contains 787,174 observed instruction records at 11,157 distinct B indexes. instruction-counts.json.gz lists every one of the 32,917 static instruction slots; the other 21,760 slots have zero observed records in this suffix, with full-run visit counts unknown. Earlier log records were overwritten before upload. The archive is complete as produced; collecting it again cannot recover the overwritten records. The log therefore supplies suffix counts, rather than counters for the full run. No diagnostic was repeated.

Largest measured source groups in the retained suffix:

| Source group | Observed instruction visits |
| --- | ---: |
| verifier_range_shaping.h:221, ARM64_SIM_L_TAG_SET(index, tag) | 202544 |
| P0x3aa4, indexed byte load | 39938 |
| P0x3aa8, indexed byte store | 24294 |
| P0x3a94, indexed halfword store | 23992 |
| P0x3a90, indexed halfword load | 19534 |
| P0x2f6c, paired zero store | 18672 |
| P0x3a80, indexed word store | 17704 |
| P0x2f5c, native bit test | 15116 |
| P0x3a70, native bit test | 14551 |

The five indexed copy sites P0x3aa4, P0x3aa8, P0x3a94, P0x3a90 and P0x3a80 contribute 125,462 observed visits together. The most-visited individual instructions are B32274..B32280, each observed 2,195 times. B32228 loads the varying source offset from fp-208: 80 sampled state strings represent 11 interval forms after scalar IDs are removed. At B32275, the destination-index register R6 has 20 sampled values. At the original first-stop instruction B31566, the 80 sampled R5/fp-208 strings have one interval form after scalar IDs are removed. These are measured local state differences; this suffix does not establish a global visit ranking or the sole cause of the processing limit.

Reconstructed the saved candidate's generated C in one managed task worktree and matched all 4,328 nonzero generated-C source records. Header records are attributed using their own filenames and lines; line 221 is the tag-set helper in verifier_range_shaping.h, rather than generated C. B-to-P mapping and source texts remain in the predecessor's retained receipt/raw files. The saved source was used for inspection only. The worktree was saved and dropped, with its record at /workspaces/kprog-raw/agenerr122/worktree-drop.log. No production commit was made. The reconstructed C intermediate was removed after analysis.

Stopped only transfer server PID 393050 after its command line matched python3 /workspaces/kprog-raw/agenerr121/server.py and archive collection completed. No background job remains for this task.

Blocker: the requested full-run instruction counters are absent from the existing capture because its circular buffer retained the final suffix. This session ends with measured instruction evidence recorded; candidate implementation, generation, bsame comparison and first-load validation remain outstanding.

Exact next step: in a new managed task worktree on current master, restore the saved dead-tag lifetime chain, reconcile its tag layout with the independently landed saved-context/link layout, and implement one frame-neutral lowering candidate covering the measured packed-tag update and indexed partial-copy groups. Keep native operations and interval/type semantics intact and use registers or existing slots, with the frame at most 512 B. Generate only post-xKDiTz under the 6 GiB generation limit; compare with the retained e9ed73f4 B using bsame.py. Reuse an unchanged or indexed B. For a changed B, claim it, load only a newly reserved key once in a 16 GiB guest outside the generation limit, record its verdict, and land only on a named-request gain. Full-run counters for a later changed B require collection that preserves records before circular-log overwrite; no repeat of the existing B's diagnostic was started.
