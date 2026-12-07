# xtetlimit143: measured Boolean-loop join state

Retained B at 0b281a7ac0 received its one whole-run counter and rotating-state diagnostic. The indexed refusal remains attached to that B. This session generated no new B and made no production change. Tetragon retained acceptances: 0/14 before and 0/14 after; representatives 0/2 before and 0/2 after. Other applications have no requests in this task.

The diagnostic completed at B22561 after 16,777,217 processed instructions, with a 488-byte frame. Counter reads and range checks passed; direct counters total 16,777,217 after the documented auxiliary entry-probe adjustment. The compressed capture is `/workspaces/kprog-raw/xtetlimit143/diagnostic/full-state.log.gz` (46,972,556 bytes). No ordinary checker load was repeated and no indexed verdict was replaced.

| Native region | xtetlimit141 visits | xtetlimit143 visits |
| --- | ---: | ---: |
| 0x1d00 | 2515387 | 3452934 |
| 0x20c0 | 1948059 | 1754788 |
| 0x2100 | 1232966 | 2431072 |

| Native head | Earlier B / visits / signatures | Current B / visits / signatures | Current snapshots |
| --- | --- | --- | ---: |
| 0x1cf5 | 22382 / 72616 / 221 | 22516 / 56564 / 446 | 2442 |
| 0x1d1f | 22709 / 82903 / 367 | 22578 / 126815 / 502 | 2010 |
| 0x1d41 | 21574 / 14105 / 0 | 21573 / 15890 / 0 | 0 |
| 0x20b8 | 21970 / 40985 / 110 | 21984 / 30509 / 0 | 0 |

Signatures are distinct explicitly captured incoming states in the retained suffix. Full counters count visits over the entire run. P0x1d41 and P0x20b8 have no explicit current incoming snapshots. Source mapping assigns native origins only to reconstructed source line/text matches: 2,698 of 2,916 generated-C BTF records match; 2,676 records also have a native instruction origin. Unmatched records remain unmapped. `native-btf-map.json.gz` retains all mapping records.

The measured removable difference is native RBP's upper 56 bits. At P0x1cf5/B22516 its physical binding is R8; B22522 moves it to R4, which is the binding at P0x1d1f/B22578. Both heads have four observed representations: 1, 0x18601, a scalar with var_off (0x1; 0x1ff00), and a scalar with var_off (0x1; 0xffffff00). Every observed representation has low byte 1. `equal-byte-evidence.json` checks every distinct captured value. `native-upper-bit-proof.json` proves mask 0xffffffffffffff00 dead from P0x1cf5, P0x1d1f, P0x1d41 and P0x20b8, visiting 293 instruction-mask pairs per head. The proof follows the native effects and source CFG with the existing dead_upper_byte_lanes call convention. Live low-byte RBP and live RBX controls both fail the dead-bit predicate as expected. Canonicalization already occurs after the later byte operation at B22585/P0x1d25; the newly proved lifetime starts at the earlier joins.

`binding-analysis.json` names every differing register and stack cell, its complete observed values, identity-independent count, conservative byte-level liveness, and a direct read witness when available. At P0x1cf5, R0/R6/R7/R9 and fp-448 are dead in the generated CFG; at P0x1d1f, R1/R2/R3/R7/R9 are dead. The differing live R8/R4 Boolean values have the equal low byte and dead upper bits proved above. fp-328 holds the packed Boolean history, with 54/50 distinct values at these heads and a direct read at B21557 followed by the lane update at B21558–B21563 and store B21570. fp-376 has distinct mode values (including 5 and 6), read directly at B22578; fp-392 has distinct bounds (including 8 and 12), read at B21568. These values remain live. Equal type/range with different scalar identity is recorded separately and does not establish equal native values. The remaining cells keep their exact direct-read or conservative alias-boundary evidence in the binding table; no native stack word is asserted dead by the retained conservative source-frame analysis.

The source worktree restored the seven production files needed to render 0b281a7ac0 for mapping. It was saved and dropped at `/workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit143-20261207T014402Z`; no production commit was made or landed. All jobs finished. Raw logs, counters and objects remain on persistent storage. The uncompressed rotating capture was compressed after analysis. Compiler rendering scratch is removed after mapping.

Exact next step: restore the 0b281a7ac0 candidate chain in a new task worktree on current master, extend the existing dead_upper_byte_lanes source-CFG proof to the earlier Boolean joins, and emit low-byte canonicalization of RBP only where that proof succeeds. Preserve live fp-328 history, mode and bound values. Regenerate post-13aOPX and post-1O5BCt, compare each with its retained B using bsame.py, then follow vindex claim/load/add for changed B. Generate the other twelve requests only after a representative gains. No further diagnostic load of 0b281a7ac0 is needed. No external blocker remains.
