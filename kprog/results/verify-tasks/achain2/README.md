# arm64 Tracee private zero frame cells

The named request post-pG39bL keeps its retained 0 accepted / 1 refused count. The retained parent cohort keeps 8 accepted / 5 refused. Application-wide totals belong to the coordinator census.

Candidate 74a5e488a4f687fe3ac1160de7835412f65486ec adds 75 production lines and one freeze record. It forwards full-width zero loads from direct private frame cells only when every read has a definitely initialized reaching zero store. Address-taken cells, partial accesses, nonzero stores and reads without definite initialization keep their original storage. The candidate was saved with wt.sh drop and did not land.

Seven boundary checks pass: initialized, uninitialized, one missing branch definition, complete branch definitions, loop entry before initialization, address-taking and nonzero storage. Python compilation passes. The retained achain1 machine IR analysis folds slots 3, 9, 10 and 11. Allocated main/helper frames change from 528/40 bytes to 512/40 bytes; rounded combined frames change from 608 to 576 bytes. The generated candidate B independently has deepest direct stack accesses of -512 in kprobe/trusted and -40 in .text. It has 28492 and 69 instructions in those sections.

The native-frame region remains 208 bytes with 148 address materializations in the retained input. These indexed accesses require alias and lifetime evidence before splitting the region. With the helper unchanged, main must lose another 64 bytes to reach 448; with helper reduced to 32, main must lose another 32 bytes to reach 480.

Fresh generation completed successfully from the candidate with its generation process under 6 GB. bsame.py reports different executable sections and relocations against the retained achain1 candidate B. vindex claim returns 1. The changed B received exactly one actual guest load. Its refusal is at B14834 after 16777217 processed instructions, with diagnostic frames 512+40. The reason is the processed-instruction limit. collect.py checked the Spark archive and individual output hashes, then added the refusal to the durable verdict index and released the claim. The source and verification commit are both 74a5e488a4f687fe3ac1160de7835412f65486ec; the B SHA-256 is d644ebf89e52be479f1cee718d4de41e1beee07001a4e8e32b0e025c503c7267.

Saved candidate directory: /workspaces/kprog-raw/worktrees-saved/kprog-achain2-20261205T120214Z.

The candidate was saved with wt.sh drop because the named request remains refused. It moves the first refusal from the earlier stack write to the processed-instruction limit; each B keeps its own verdict. Generated-frame-evidence.json and slot-evidence.json record the remaining allocation gap. No generation or guest load remains running.

Next: start a fresh task worktree at current master, inspect the B14834 limit and the active control-flow state in the retained log, then reduce the still-live native-frame/scalar-spill storage with byte-access evidence. Start from slot-evidence.json, generated-frame-evidence.json, records.json, the retained candidate.patch and saved worktree commit. Main needs another 64 bytes with the unchanged helper, or another 32 bytes if helper reaches 32. The zero-cell candidate alone does not meet that allocation budget. Generate only post-pG39bL, compare with the indexed candidate B using bsame.py and claim only a genuinely changed B for its first load.

Raw outputs and scripts: /workspaces/kprog-raw/achain2/. Compiler intermediates: /var/tmp/kprog-tmp/achain2/. The candidate patch is retained under the raw root. No retained object was reloaded.
