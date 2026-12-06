xtetlimit137: measured packed Boolean publication group.

Saved production candidates, not landed:
- c9c7f7f2b1 Recover retained 496-byte lowering for measured publication work (nine production/evidence paths, 2,323 additions and 54 deletions; saved xtetlimit136 chain on master 11d650b6bb).
- 48fdbf2649 Simplify exact packed Boolean lane publication (one production path, five additions and eight deletions).

The xtetlimit136 full-run diagnostic completed successfully at 2026-12-06T23:28:22Z. Each compared run processed 16,777,217 instructions. Its complete counter array covers all 55,205 executable slots, with zero kernel-read failures and zero out-of-range indices. Reading comparison.json identifies these observed visits:

| P region | xtetlimit131 | xtetlimit134 | xtetlimit136 |
| --- | ---: | ---: | ---: |
| 0x1d00 | 2,723,901 | 2,285,972 | 1,942,466 |
| 0x2100 | 2,248,776 | 1,649,755 | 1,079,904 |
| 0x1f40 | 1,689,911 | 1,139,522 | 945,139 |
| 0x20c0 | 1,517,616 | 1,818,641 | 1,768,512 |
| 0x2080 | 761,850 | 850,433 | 957,129 |
| unmapped | 2,892,494 | 4,082,120 | 4,174,836 |

The last round reduced mapped visits most in 0x2100 (-569,851), 0x1d00 (-343,506) and 0x1f40 (-194,383). The leading mapped group remains 0x1d00 (11.578%), followed by 0x20c0 (10.541%). Unmapped records account for 24.883% and keep no native attribution. The leading group's P0x1d30 word publication accounts for 820,290 visits, MOVZX P0x1d2c for 263,787 and CMP P0x1d38 for 164,058. The runs reached their processing limits at their respective traversal positions.

The existing closed-lifetime proof selects the indexed publication group, proves its four lane indices and Boolean source, and preserves native scalar/map-value recovery. The candidate uses clear-and-insert bit assignment, preserving all other lanes including the all-one seed, and removes the redundant source-value mask. The existing final interval identity stays in place. This follows design.md's faithful ISA interpreter sentence without inserted checks. Native P, the checker and the loader have zero changes. A freeze-open row names the measured P0x1d30 evidence before the production change.

Validation passes 128 exhaustive lane assignments, 14 CFG guards, 500 exhaustive CFG model cases and 2,048 representation comparisons. Native rendering checks the selected publication and prior condition sites, retaining the wider observation at P0xb38. The generated publication still has ten directly attributed B instructions; its changed arithmetic includes one frame load. The complete generated program has one fewer instruction slot.

Both named requests generate at 48fdbf2649e7e67f755ddf03864e3e1e66a3bd3f with empty source diffs, under the generation-only 6 GiB limit: post-13aOPX in 102.7 seconds and post-1O5BCt in 100.6 seconds. Both have 496-byte frames and 55,204 executable slots, versus 496 bytes and 55,205 slots at d295d49346. Both compare different from their retained d295d49346 B using bsame.py.

post-13aOPX reserves its key and receives one stock-checker load outside the generation memory limit. B at 48fdbf2649 is refused at the processing limit: 16,777,217 processed instructions, first refusal B22589, frame 496 bytes. The exact generated source record maps B22589 to P0x20c6, MOV R8,QWORD PTR [RSP+0x38], in the existing saved-value/tag recovery. Its native source record is retained in instruction-evidence.json. The reconstruction matches 2,724 source records exactly; 243 other records remain unmatched and receive no attribution. post-1O5BCt reuses the indexed refusal with zero additional loads. Claims: one reserved, one retained, zero busy. Actual loads: one; durable adds: one. verify-identity.json records the verification source commit and binary hashes. Previous B and verdicts remain retained.

Application counts: Tetragon retained landed acceptances 0/14 -> 0/14; measured representatives 0/2 -> 0/2. BCC, Cilium, Katran, OTel and Tracee each have 0/0 -> 0/0 named requests. The other twelve Tetragon requests have zero generation because the representatives have no acceptance gain. Production changes landed: none.

The task worktree was saved and removed at 2026-12-06T23:48:21Z: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit137-20261206T234821Z. Compiler scratch /var/tmp/kprog-tmp/xtetlimit137 is removed. Raw B, logs, contexts, generation identities and instruction evidence remain under /workspaces/kprog-raw/xtetlimit137/. No background job remains.

Exact next step: collect one full-run diagnostic for the changed 48fdbf2649 B alongside its existing indexed refusal, using the working x86 counter capture, then compare its complete regions with xtetlimit136. Do not repeat an ordinary load of this B. Include exact source mapping and the P0x20c6 saved-value recovery group when selecting the next measured lowering change. Restore the saved c9c7f7f2b1 + 48fdbf2649 chain in a fresh task worktree; preserve scalar/map-value recovery and the 512-byte frame bound. Generate only these two still-refused representatives, compare against this retained B, and claim/load only different reserved B once. A named gain enables generation of the other twelve and landing with wt.sh.

Blocker: the changed representatives remain refused at the processing limit; no external blocker.
