The xtetlimit141 counter diagnostic completed at 2026-12-07T01:09:30Z with capture exit 0 and analysis exit 0. Its B at caee535dbe remains refused at B21798 after 16,777,217 processed instructions, frame 488 B. This session reads the retained diagnostic and does not reload that B.

The 64-byte native regions P0x1d00, P0x20c0 and P0x2100 have respectively 1,981,236 / 1,772,232 / 1,089,328 visits at xtetlimit138 (48fdbf2649); 2,294,472 / 1,810,724 / 1,105,576 at xtetlimit140 (fd091a4b95); and 2,515,387 / 1,948,059 / 1,232,966 at xtetlimit141 (caee535dbe).

| Native join | xtetlimit138 visits; signatures/snapshots | xtetlimit140 visits; signatures/snapshots | xtetlimit141 visits; signatures/snapshots |
|---|---|---|---|
| P0x1cf5 | 65,369; 204/1,202 | 66,552; 235/1,208 | 72,616; 221/1,708 |
| P0x1d1f | 75,067; 321/2,018 | 76,376; 390/2,038 | 82,903; 367/2,574 |
| P0x1d41 | 11,776; unavailable | 12,172; unavailable | 14,105; unavailable |
| P0x20b8 | 37,079; 165/962 | 37,755; 185/964 | 40,985; 110/784 |

Visits are full instruction counters. Signatures are distinct explicit incoming snapshots in a rotating retained suffix, with consistent scalar-ID renaming inside each snapshot. No explicit incoming snapshot was retained at P0x1d41. Signatures measure the observed suffix, not global distinct-state cardinality.

Remaining varying bindings include fp-328 (packed Boolean history), fp-368 (mode), fp-384 and fp-488 (loop bounds), fp-408 (induction values), fp-456 (map-value offsets 24,336 and 24,372) and fp-400 (R10 restored from the immutable native cell at -256). The packed history and native control values remain present. The fp-400 reaching stores map to native restores P0x1cff, P0x20bd and P0x2109; the closed-lifetime proof identifies their equal saved value.

Candidate 0b281a7ac0 restores the saved caee535dbe lowering chain on current master and admits scalar-only and map-value-only saves in the existing exact save proof. Previously its final check required the union of both types, although every path had already been checked against the supported type set. The three native scalar saves are P0x16df (R10), P0x16e8 (R8) and P0x16f2 (RSI); all recorded incoming source contexts are scalar. Nine restores use their saved representatives without a tag-dependent materialized-byte branch. The proof retains aligned allocated cells, full-word dominating stores, immutability and helper-alias restrictions. Native effects, flags and iterations stay present. Design sentence: “a once-verified, faithful ISA interpreter — specialized to the target.”

Checks pass: 130 tag-set membership (inside and outside the recorded set) and partial-save cases; 14 CFG guards; 500 exhaustive CFG cases; 2,048 representation comparisons; 9,920 backward-liveness comparisons; 3,072 one-write seed prefixes. Production changes are nine paths, 2,359 insertions and 54 deletions including the saved chain and freeze evidence. The increment from caee535dbe is two proof predicates, their explanatory comment and eight freeze evidence rows.

xtetlimit142 completed: measured loop-head comparison, scalar-save lowering candidate and both representative verdicts recorded.

Candidate 0b281a7ac0: Preserve exact scalar saves across Boolean loop restores. Unlanded, saved at /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit142-20261207T012209Z. Nine production/evidence paths, 2,359 insertions and 54 deletions including restored caee535dbe chain; increment from caee535dbe changes two proof predicates, adds two comment lines and eight freeze evidence rows. Design sentence: “a once-verified, faithful ISA interpreter — specialized to the target.” The existing immutable full-word save proof now accepts nonempty scalar/map-value subsets, including scalar-only saves. Three native scalar saves have nine exact restores without a tag-dependent materialized-byte branch. Every recorded incoming context at P0x16df/R10, P0x16e8/R8 and P0x16f2/RSI is scalar. Alignment, allocated-cell, dominance, no-intervening-write and helper-alias proofs remain present.

Predecessor caee535dbe diagnostic completed 2026-12-07T01:09:30Z, capture exit 0 and analysis exit 0. This session read it once with no reload. B21798, processed 16,777,217, frame 488 B. Region visits at P0x1d00/P0x20c0/P0x2100: xtetlimit138 1,981,236/1,772,232/1,089,328; xtetlimit140 2,294,472/1,810,724/1,105,576; xtetlimit141 2,515,387/1,948,059/1,232,966. Observed distinct incoming signatures at P0x1cf5/P0x1d1f/P0x20b8: 204/321/165 -> 235/390/185 -> 221/367/110. head-comparison.json records separate full counters and suffix snapshot coverage. P0x1d41 has no explicit retained snapshot. Packed Boolean history, mode, index/bound and map offsets stay live. fp-400's R10 restores use the same immutable native -256 cell; the candidate removes the unnecessary general restore selection there and in two other scalar cells.

Checks passed: 130 tag-set membership (inside and outside the recorded set) and partial-save cases; 14 CFG guards; 500 exhaustive CFG cases; 2,048 representation comparisons; 9,920 backward-liveness cases; 3,072 one-write seed prefixes.

Both representatives generated at 0b281a7ac0. Frame 488 -> 488 B; instruction slots 54,818 -> 54,688. Both differ from caee535dbe under bsame.py. post-13aOPX claimed once and received one actual stock-checker load: refused at B22561 after 16,777,217 processed instructions, frame 488 B, durably indexed; vlog.py summary retained. post-1O5BCt reused that candidate's indexed refusal for identical B, with zero load. verify-identity.json names verification source and binary hashes. Validation completed 2026-12-07T01:21:59Z. Loads ran outside the generation-only 6 GiB limit. The other twelve requests were not generated because there was no named gain.

Retained landed counts before -> after: Tetragon 0/14 -> 0/14; representatives 0/2 -> 0/2, both refused at the candidate. BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0 within task scope. No production landing.

All task background jobs completed; no running job remains. Worktree saved/dropped at 01:22:09Z. /var/tmp/kprog-tmp/xtetlimit142 contained no remaining intermediates after generation and its empty directory was removed; no raw data was removed. Objects, actual load log, claims, indexed verdict evidence and per-request generation records remain under /workspaces/kprog-raw/xtetlimit142/.

Exact next step: run the one allowed counter/state diagnostic for the newly refused B at 0b281a7ac0, using its retained post-13aOPX object and an exact source map. Compare its loop-head signatures with caee535dbe, and change the next measured dead/equal source value. Restore candidate 0b281a7ac0 in a new wt.sh worktree on current master only when implementing that next fix. Generate no other twelve requests until a representative gains. No repeated generation or ordinary load is needed for either representative at this candidate.

Blockers: the new B still reaches the processing limit. No external blocker.
