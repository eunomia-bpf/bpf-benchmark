Copy/fill candidate verdict, round 110

The round-109 pipeline ended successfully at candidate e671b53ab033608ccc3afe955659c0056a68cb0f. Both named requests generated from that clean source with matching start/end content identity a65a91190c8629678d684ac2982a2b2efd0111043755aedfc543b92b6517b31d. The verification driver used the same candidate commit. This round read the completed evidence; it generated and loaded no additional B.

Both post-fg2gAp and post-vGBOlO differ from their round-107 objects according to bsame.py. Each has a 520-byte main frame and a zero-byte .text frame. post-fg2gAp claimed reserved and received one ordinary load, refused at B364 after 328 processed instructions: invalid write to stack R10 off=-520 size=8. post-vGBOlO claimed retained: its canonical B/context matches that refusal, so its driver stopped without a load. The indexed verdict is retained for both requests. The shared index key is ade7d05fa3335647d7896e962dbad247c351843cb4385340d5d3586b523a34cb.

B364 is a 64-bit store of R3 at R10-520. Its nearest BTF record is B363, the generated conditional transfer for P0x176; the retained native proof identifies P0x174 as test edx,edx and P0x176 as je 0x30a. This is a backend spill adjacent to that source transfer. The retained object contains 1,030 accesses to frame offset -520; full instruction mappings are in /workspaces/kprog-raw/copyhelper110/evidence.json. The receipt keeps the first sixteen and the full evidence hash. The frame must fit the ordinary checker limit before later candidate paths can be assessed.

The diagnostic of the retained B at ccd11b241ed56b12bc98f69ec2935882d81ae974 completed and its full-state log was compressed. Its 1 GiB buffer retained 499,592 instruction visits across 1,637 distinct instructions. The terminal record has 16,777,217 processed instructions against limit 16,777,216 and frame 512. These measurements remain attached to that B and do not change its indexed verdict.

The most visited captured branch is B97152 (1,090 visits), mapping to P0x446f, add r13,QWORD PTR [rsp+0x20]. Branches at B104554/B104571/B104583 map to the P0x4468 byte load; B104919/B104929/B105195/B105241 map to the P0x446c byte store; each has 969 visits. At B97151 the sampled R1/fp-344 intervals have eight distinct shapes after scalar identifiers are removed: lower bounds 496 through 552 in steps of eight, with corresponding upper bounds 4596 through 4652. At B104549, P0x4466, the sampled R7 values include 0, 2, 4, 6 and bounded ranges ending 4088 through 4094. histogram.json retains sampled states and source mappings. The measured later lowering target is the byte-copy tail at P0x4466-P0x446f.

No candidate gained, so no production commit landed. The clean copyhelper109 worktree was saved and removed with wt.sh drop at 2026-12-06T04:03:50Z. Its seven candidate commits and empty uncommitted diff are preserved in /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper109-20261206T040350Z. Candidate tip: e671b53ab0 Trace guarded copy lengths through full register moves. Earlier candidates: fe17f76289, 3b93cde781, 5d2125e501, 1b97058dd5, fc58297ec5, 1ecb7a914a. Compiler products under /var/tmp/kprog-tmp/copyhelper109 were removed after instruction evidence was retained. Raw objects, logs, measurements and saved patches remain on /workspaces.

Retained counts before -> after, without a census refresh:
- Named x86 Tetragon: 0/2 -> 0/2.
- Copy/fill cohort: 33/43 -> 33/43.
- x86 Tracee: 7/8 -> 7/8.
- arm64 Tracee: 26/31 -> 26/31.
- Named arm64 Tetragon: 0/2 -> 0/2.

Exact next step: restore the seven saved candidate commits in a fresh task worktree through wt.sh, inspect the private spill lifetimes responsible for offset -520, and reduce the frame by at least eight bytes while preserving all source values and ordered accesses. Generate only the two still-refused named requests after that compiler change, compare against the round-109 B, and use the indexed first-load protocol only for a changed, unrecorded B. Once the frame fits, use the retained byte-tail histogram above to guide the next lowering change. Keep the existing refusal attached to e671b53ab0.

Blocker: candidate frame 520 exceeds the 512-byte checker frame limit. Background jobs: none; predecessor PIDs 422709 and 426726 exited, generation.exit/pipeline.exit/analyze.exit are all zero. This session's named verdict-and-cause step is complete.
