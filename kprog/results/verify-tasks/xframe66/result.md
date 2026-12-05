# x86 frame representative measurements

Source: b4c7984a3be2ff1d1976111b9e8b704cb8f91550. Generation tool source: c65d03ba6587a59916d4e33853e8757c12664b10. Production changes, candidate commits, landings, generation reruns, claims and checker loads this session: 0.

The predecessor finished generation and its sweep with exit 0 at 20:20:12Z. Requests post-0s9h2j, post-ule59I and post-vH7E0H each retain an 880-byte function frame and 896-byte rounded chain. Zero-cell forwarding, rematerialization, lifetime reuse and byte-cell packing each report no changes for every representative. Each regenerated B compares same with its most recent retained B in xframe61 or xframe63. All three canonical B digests are 7e0cd0897159ed9660ab99b69cf56c474d4b4cfaa70d634db6a960da668f6f9f. The same result stops before any claim or load. Earlier checker verdicts stay attached to their original B and generating commits; no new checker verdict is asserted here.

## Measured cause and instruction evidence

Each B contains 1,113,556 instructions. Its first direct frame access below -512 is B2: opcode 0x7b, store r0 at r10-648, bytes 7b0a78fd00000000. The deepest direct access is -880. instruction-evidence.json records exact instruction indices and bytes, independently read from the generated executable section.

The packed MIR inventory for post-0s9h2j contains 80 eight-byte spill cells and 30 eight-byte local cells. The existing reuse pass admits 109 direct-access cells and excludes one address-taken cell. Its conservative CFG liveness reaches 109 cells at bb.188151, direct-access ordinal 3 (zero based). Its interference graph has 109 vertices, all degree 108, and assigns 109 storage groups with zero mappings. Thirty-three cells also have reads without a proven full reaching initialization on every CFG path; those remain private under the existing pass. These are measurements of that analysis, not a claim that every abstract CFG path is feasible.

The measured block stores r0 in temporary slot342, loads slot311, shifts right and left by 32 to preserve its upper half, combines that half with a new lower-half value, stores slot311, and reloads slot342. Full instruction windows, the complete peak cell set and the first initialization counterexamples are in liveness.json. Several local cells have volatile accesses; instruction windows and the prior inventories retain those annotations. This measured frame allocation does not obtain a reduction from disjoint-lifetime sharing, and no scalar-only representation change has yet been justified for the high-half-preserving cells.

## Counts

| Application | Named cohort accepted before -> after | Cohort size | Prior measured | Unmeasured |
| --- | --- | --- | --- | --- |
| Tetragon | 0 -> 0 | 33 | 32 | 1 |
| Tracee | 0 -> 0 | 19 | 3 | 16 |

Retained census25 application acceptance: Tetragon 68/116 -> 68/116; Tracee 132/165 -> 132/165. This session performs no census refresh. Its three representatives belong to Tetragon. Counts include no new acceptance.

## Completion and next step

This step ends with the measured cause and instruction evidence recorded. No production transformation was selected, so no freeze-opening row or landing was needed. The clean xframe65 worktree was saved and dropped at 20:36:42Z, before its 22:42Z TTL; saved record: /workspaces/kprog-raw/worktrees-saved/kprog-xframe65-20261205T203642Z. Its compiler scratch contained zero files; the empty directories were removed. All generated B, compressed MIR, logs, inventories and prior receipts remain on /workspaces. Background jobs: none.

Exact next step: trace post-0s9h2j slot311's upper-half-preserving update at bb.188151 to the generated typed field, then establish which tag/scalar fields can use narrower storage before register allocation. Measure a representation change on this one representative first. Keep pointer cells typed and preserve volatile accesses; any private-map scalar spill representation must retain the original interval facts at reload. Once a committed-source candidate reduces the rounded chain to at most 512, compare it against the retained B and follow the shared verdict claim protocol for its first eligible load. Apply a beneficial change to the other two representatives, land when the named requests gain, then generate the remaining refused cohort. The seventeen requests in xframe65/unmeasured.tsv remain the exact unmeasured set.

Raw measurement root: /workspaces/kprog-raw/xframe66/. Predecessor generation and sweep root: /workspaces/kprog-raw/xframe65/. diagnose.py accepts the source checkout as its first argument and instruments the existing reuse pass at function return; it neither edits MIR nor generates B. Validation: predecessor generation/sweep exit 0; three same executable comparisons; independent frame instruction decoding; diagnostic script compilation and graph/count consistency checks.
