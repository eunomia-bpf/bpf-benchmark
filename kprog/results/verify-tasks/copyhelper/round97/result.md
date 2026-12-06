Copy/fill candidate verdict, round 97

Completed copyhelper96's pipeline step at production and verification source 92c892c641491f401a9cb58589cb7c04b84e4212. Generation completed for post-fg2gAp and post-vGBOlO, with clean matching source identities. Both executable objects differ from their retained round94 objects under bsame.py. Both measure .text = 0 bytes and kprobe/trusted = 520 bytes of frame storage.

post-fg2gAp received its first stock-checker load and indexed refusal. The first refusal is B475427, a 64-bit compiler stack store to frame offset -520, after 230,503 processed instructions; reported stack depth is 512. Its debug range B475418..B475431 attributes the store to generated source line 13604, the private-stack comparison at P 0x4583. The decoded native source operation is cmp DWORD PTR [rsp], 8. Instruction mapping and emitted frame choices are recorded in instruction-evidence.json. The frame choices were 528, 528 and 520 bytes, with the tag-word storage candidate selected. The earlier interval refusal of B at 29c24ce75f remains recorded at B576408; this new B stops earlier at the frame limit, so this load establishes no verdict for the later copy operation.

post-vGBOlO's index claim returned retained with the same executable/context key and reused post-fg2gAp's refused verdict. It was not loaded. All three pipeline exit files are 0. One actual load, one reused index verdict, two generated requests, zero additional claims, generations or loads in round97. Index key: 78e4d9732738dff940d33a27a044f15a3d163ec4b9d7f177e34279813dc73c92. The raw checker log remains /workspaces/kprog-raw/copyhelper96/loads/loads-post-fg2gAp/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp.log.gz.

Counts before -> after (round95 retained basis; no new census): named x86 Tetragon 0/2 -> 0/2; copy/fill cohort 33/43 -> 33/43; x86 Tracee 7/8 -> 7/8; arm64 Tracee 26/31 -> 26/31; arm64 Tetragon 0/2 -> 0/2. Counts outside the named requests are retained receipt counts.

No production change landed because neither named request gained. Candidate commits were saved and the copyhelper96 worktree was dropped through wt.sh at 2026-12-06T01:06:44Z. Saved patches: /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper96-20261206T010644Z/.
92c892c641 Preserve guarded qword copy intervals in x86 emission
8332ba9cdd Remove unreferenced private cells after scalar reconstruction
a84ad89ca1 End full-width helper output lifetimes at their definitions
58a93e8e58 Recover width-preserving frame storage candidate

Cleanup: removed completed /var/tmp/kprog-tmp/copyhelper96 compiler products, 53 files totaling 825,062,332 bytes; preserved 22 scratch log and JSON/JSONL records under /workspaces/kprog-raw/copyhelper97/scratch-records/. The inventory is cleanup.json. Generated B, source identities, checker logs, indexed verdicts, measurements and saved candidate patches remain on persistent storage.

Exact next step: restore the saved four-commit candidate chain in a fresh authorized task worktree. Inspect the private-cell and temporary lifetimes around the comparison at P 0x4583, and reduce the measured 520-byte frame by at least 8 bytes through semantics-preserving storage reuse. Generate only the two still-refused requests with the generation-only 6 GB limit; measure frames, compare against these round96 B objects using bsame.py, then claim and load changed B once. Preserve the indexed refusal when B is unchanged. After acceptance, land the production change; otherwise record the next first refusal and source mapping.

Blocker: the candidate B exceeds the 512-byte stack-frame limit. No running background jobs remain. This verdict-and-mapping step is complete.
