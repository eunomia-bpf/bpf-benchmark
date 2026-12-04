# Arm64 auxiliary frame lifetimes and storage

The 15-request check at ccdcddf7485a2ce6d5632d691186f6597c7866fb records 13 first loads of changed B and 2 retained verdicts. Generation used the task worktree, per-request B comparison with bsame.py, the shared verdict index, recorded map shapes, and one arm64 KVM verification guest. kprog/verify is at 508fd438b146880fc4b7de0b44b8087745cb7257; provenance31.json records the actual loader and guest script hashes.

Tracee's tested requests change from 3/15 accepted to 5/15. Newly accepted requests are post-RMTm3H, post-bVURI0. post-bVURI0's pre-rebase candidate was accepted with 85,639 processed instructions and 416-byte stack depth. programs.tsv records the final combined-source verdict. The original cohort plus the nine added requests changes from Tracee 3/25 to 5/25; Tetragon stays 0/33. The 43 handed-off requests keep their retained verdicts and were not regenerated here. These are cohort counts; the coordinator census owns application-wide totals.

The production changes retain per-read representatives, end auxiliary stores after their last read, preserve saved-word provenance only through complete writes, and reuse direct private frame objects only across disjoint machine lifetimes. The interpreter's architectural bytes and operations stay unchanged. Seven focused lifetime checks pass. The 15 native proof objects have identical executable content to the retained objects. No timing run occurred.

The rebase preserves master's source_states export and its caller in the range analysis. The final combined-source requests were regenerated after that merge. production-commits.txt names the landed commits; production-rebased31.txt retains the tested commit sequence. Four dated freeze exceptions continue the authorized verification changes after UTC midnight. The production delta is 221 inserted and 23 removed lines across four compiler files, plus the exception records. No standalone test files or new runtime switches were added.

The offline half-cell analysis produced the same frame allocations as the landed reuse pass for post-TNNfTY and post-X3O2c5; halves31-probe.json retains those observations. It has no production change.

handoff.json groups every request: 44 range/pointer requests for arange, 8 instruction-capacity requests for alimit, 1 frame requests, and 5 accepted requests. The six asubptr requests are grouped by their actual first refusal. Latest refusing-instruction windows are in verdicts/*-refusal.txt.

The measured B objects come from ccdcddf7485a2ce6d5632d691186f6597c7866fb. The final landing also includes master's concurrent copy-helper change in verifier_shaping.py; completion.json records both source hashes. The next census compares B generated from landed master with the retained B and obtains first verdicts only for changed objects.

latest-refusals/ contains the current refusing-instruction windows. verdicts/post-RMTm3H-refusal.txt and verdicts/post-X3O2c5-refusal.txt retain the pre-rebase frame windows; post-RMTm3H is accepted in the measured combined-source run, and post-X3O2c5 now has a range refusal.
