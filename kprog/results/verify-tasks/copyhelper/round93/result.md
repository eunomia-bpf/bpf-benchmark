Copy/fill scalar storage, round 93

The copyhelper92 pipeline completed with exit 0. Both named requests remain refused at source and verification-tool commit e75b190f731bc1f18f40d3cde704328c86467751. Both generated B differ from round91 according to bsame.py. post-fg2gAp received one first load in round92; post-vGBOlO reused its identical indexed B and context verdict. This session performed read-only index lookups and zero loads.

The first refusal is B5: invalid write to stack R10 off=-544 size=8; processed 6 instructions; stack limit 512 bytes. The shared indexed key is 1ec56d85f2ad850a3daeb3cae6e24eacbe674a298cae40cb9b64549c43649450, bytecode digest 39453456bd1974abe0b2e89b26c4c5db8eee63b25f595255e15edfc9fca8702a. The original indexed log remains /workspaces/kprog-raw/copyhelper92/loads-post-fg2gAp/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp.log.gz.

Frame measurements: width-only source 82152e4f11 measures 520 bytes; iterative boundary candidate e75b190f73 measures 584 bytes, an increase of 64 bytes. The latter has 73 eight-byte storage objects after packing. Eight exit-boundary splits were recorded; six originate from slot 351. No measured acceptance gain supports landing the boundary changes.

The next measured frame contributor is slot 399: the split from slot 358 at boundary line 1603476 with two selected stores. Slot 399 remains an eight-byte object after packing at storage ordinal 68; the final layout's object at ordinal 68 has offset -552. The first refusal's final object 67 is at -544. evidence.json preserves both complete compact object tables and the split records, without assuming that ordinal identity proves value identity across compiler stages.

Saved production commits, unlanded:
- 82152e4f11 Preserve scalar widths until frame packing.
- 16d7ee8316 Split scalar exit storage before full-width joins.
- e75b190f73 Process scalar boundary splits iteratively.

wt.sh drop copyhelper91 saved the candidate chain and removed its worktree at 2026-12-06T00:15:47Z. Saved patches: /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper91-20261206T001547Z/. The boundary changes remain saved with their measured evidence and are not landed.

Retained counts before -> after: named x86 Tetragon 0/2 -> 0/2; copy/fill cohort 33/43 -> 33/43; x86 Tracee 7/8 -> 7/8; x86 Tetragon 0/2 -> 0/2; arm64 Tracee 26/31 -> 26/31; arm64 Tetragon 0/2 -> 0/2. These are round92's retained counts, not a new census. All earlier verdicts remain attached to their original B and source commits.

Exact next step: recover the saved source through width-only commit 82152e4f11 in the next authorized task worktree. Use the measured slot-358/399 split above to examine the full-width cell's lifetime and storage interference before retaining another boundary split. Measure the touched frame first; then generate only these two still-refused requests, compare each with its retained B using bsame.py, and use the verdict index before any first load. Keep 16d7ee8316 and e75b190f73 unlanded unless a changed candidate has its own measured gain.

Blocker: candidate frame 584 bytes exceeds the standard checker's 512-byte stack limit. No background jobs remain from this task. The predecessor PIDs 137411 and 137830 have exited.

Cleanup: removed compiler intermediates from /var/tmp/kprog-tmp/copyhelper91 and copyhelper92, totaling 2,713,054,525 bytes. Preserved 59 non-product files, including all scratch logs and JSON/JSONL records, under /workspaces/kprog-raw/copyhelper93/scratch-records/. cleanup.json lists every removed product and preserved record. Raw generation outputs, B objects, results, checker logs, and saved patches remain on /workspaces.
