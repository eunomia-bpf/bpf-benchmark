# arm64 Tetragon scalar-range and frame handoff

Run atetr3 retained six candidate loads: two requests at each of three candidate commits. Each distinct B was compared with its previous B by bsame.py, claimed, loaded once, and recorded in the shared verdict index. The present receipt rereads those records and performs read-only comparisons and index lookups.

Tetragon named cohort: 16 requests; before 0 accepted / 16 refused; after 0 accepted / 16 refused. programs.tsv keeps the latest measured candidate for post-BZEDvA and post-JJoagQ and the retained baseline for the other 14 requests. These are cohort counts; application-wide counts belong to the coordinator census.

## Source and target evidence

P loads a 32-bit value, compares it with 4, and takes the higher-value branch away from the indexed load. The reaching source interval is [0,4]. Its four-byte indexed read spans map-value bytes [24224,24243] in a 25632-byte value.

For post-BZEDvA the source instructions are at 0x174 through 0x184; for post-JJoagQ they are at 0x128 through 0x138. diagnosis.json records the instructions. The baseline target instructions refused at B5586 and B5498 respectively, with stack depths 424 and 432. The address copy uses a 64-bit left/right shift pair before a separate 32-bit comparison; the checker keeps its offset upper bound at 0x3fffffffc.

The candidate commits preserve the narrow scalar identity through the existing arm64 lowering representation. Six recorded loads remain refused:
- df3d607bb3: post-BZEDvA B158871, R10 offset -624; post-JJoagQ B159831, R10 offset -608.
- bf5b5a6717: post-BZEDvA B159865, R10 offset -624; post-JJoagQ B159108, R10 offset -608.
- 1a25643059: post-BZEDvA B143313, R10 offset -616; post-JJoagQ B141528, R10 offset -608.

Each reported access is a four-byte stack write beyond the standard 512-byte frame. The latest candidate objects both contain stack offsets down to -680. frame-comparison.json preserves the static offset measurements. vlog.tsv preserves all eight baseline/candidate log summaries; records retain each B, its generation commit, load-tool commit, context, and comparison.

## Per-request group evidence

All 16 requests have byte-identical native objects and metadata within two entry groups: generic_kprobe_filter_arg has 14 members and generic_retkprobe_filter_arg has 2. candidate-first-refusals.tsv records hashes and the latest candidate representative's first refusal for every member. Its evidence_scope distinguishes the two directly loaded candidate requests from the 14 identical-input group mappings. The latter keep their earlier per-request B and verdict in programs.tsv. The group mapping documents identical generation inputs; it does not report 14 additional generated objects or loads.

## Saved candidates

The three candidate commits were saved and the atetr3 worktree was removed through wt.sh drop. saved-candidates.txt names the exact patch directory and commit ids. evidence.tar.gz retains the patches, eight checker logs, six load contexts, and effective-source metadata. The production candidates remain unlanded; this publication contains receipt files.

The next step is the arm64 frame task in result.md.
