# Tracee shared-fill interval evidence

Request: arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz. Retained source and verification commit: f90d6ed7965889ef8e78a9b07d759e0ef4dd72e6. Its indexed B stays refused at 16,777,217 processed instructions, first refusal B23102, frame 288 bytes. Tracee named cohort: 2/3 before and 2/3 after; requested program: 0/1 before and 0/1 after.

This session completed the retained-capture interval and tag investigation. It restored the four saved production files in the agenerr85 task worktree and checked their Git object identities against f90d6ed796. The worktree was saved and removed at /workspaces/kprog-raw/worktrees-saved/kprog-agenerr85-20261206T021300Z. No production change was selected or landed. Generation, bsame comparisons, claims, ordinary loads and new captures are all zero. No background job remains.

## Values distinguishing the recorded states

At fill test B18905, 352 full snapshots have 323 value shapes after removing numeric reference identities. The iterator index R1 has interval 0..2147483647 before its comparison with R8. R8 and fp-224 hold length 1..4095 in 346 snapshots and constant 1 in six. The bufs destination in R6/R9 has five offset cases: 0..16383 (304 snapshots), 0..16381 (18), 8192..16382 (12), 12288..16383 (12), and exactly 16383 (6). R7 and its fp-232 spill have twenty scalar interval shapes, including constant 16384 and successive unsigned word-subtraction intervals. The complete bounds and frequencies are in retained-state-values.json.

Other saved metadata also differs: fp-112 contains 0xbb000b, 0xb0000 or 0xbb0000; fp-120 contains 0xb0bb006, 0xbbb006 or 0xbbbb006. These distinctions remain after numeric identities are removed. Alias equivalence patterns are retained separately; the summary makes no claim that any two checker states can merge.

At P+0x4a7c, B26034 has 630 full snapshots and 551 value shapes; at P+0x4ba4, B26550 has 679 snapshots and 594 shapes. Their fp-232 scalar spills have eighteen and nineteen interval shapes, respectively. Both tag reads load fp-128, whose value is 0x66bbbb00 in every snapshot; shift by 20 produces 1643 and mask by 15 produces tag 11 in every one of the 1,309 recorded decodes. Tag 11 is SAVED_SCALAR. The selected saved value at fp-32 has scalar(umin=1) in all those snapshots. The selected tag itself contributes no observed split at these sites.

## Native control-flow evidence

The fill region is reached by shared native control flow. P+0x3210 assigns fresh w22 = 16384, but P+0x4ba8 branches directly to P+0x3214, skipping that assignment and reusing the memset call at P+0x3220 with recurrent values. This explains why assigning the entire B18892-B18921 region only to a fresh-counter path loses the relevant context. B26056 reloads fp-232 into R7 and B26059 returns to B18887, carrying that scalar into the fill. External B edges into the surrounding common block are recorded in fill-incoming-edges.json; spill definitions include native recurrent W22 subtraction sites, listed in spill-source-mapping.json.

The measured state distinctions are the recurrent word scalar, destination offset, fill length and other saved metadata. The fixed selected scalar tag and changing numeric reference identities alone do not explain them. The retained tail establishes these distinctions, without identifying a unique cause for the complete processing-limit total. No observed value is substituted for a statically established source invariant.

## Validation and exact next step

The analysis counts instruction records separately from state snapshots and notes. Eleven selected instruction counts match agenerr84, including B18906-B18908 at 970 visits each. All 1,309 selected tag decodes are checked against 11. Four restored production file identities match the retained source commit. Input digests are in input-identities.json. No checker setting, source program, paper or timing path changed.

Next step: restore the saved f90d6ed796 candidate in a fresh task worktree. Trace W22 and W13 definitions across P+0x3210, the recurrent W22 subtraction sites, P+0x4a7c/P+0x4ba4 and the P+0x4ba8 -> P+0x3214 edge. Establish the static recurrence and liveness facts for the common fill before choosing a semantics-preserving lowering change. Preserve unsigned 32-bit subtraction and all destination intervals; observed tags alone are not static facts. Add the evidence-specific freeze-open row, check the chosen transformation, commit, generate only post-xKDiTz, compare against the retained B with bsame.py, claim and load only a changed B once, and land on a named-request gain. The retained B needs no capture or ordinary reload.

Blocker: no operational blocker. A production transformation with a static semantic argument remains to be selected; the evidence step is complete.
