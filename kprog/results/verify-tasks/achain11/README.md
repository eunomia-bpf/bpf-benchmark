# post-pG39bL traversal scalar identity

Named arm64 Tracee cohort: accepted 0/1 before and 0/1 after; refused 1/1 before and 1/1 after. Full application counts remain with the coordinator census. This session generated zero B, performed zero verdict loads and performed zero logging-only loads. B at source and verification commit 4c50b016f411b645d4a35bb4912f275209cb5539 keeps its indexed processing-limit refusal. Retained B SHA256: 28ba2da1a6c1b0cf3d6ded6f089a82e6a17cbf474c617a8702b38493bfb179ae. The achain10 diagnostic recorded 16,777,217 processed instructions and a 512-byte stack.

## Measured instruction finding

The achain10 histogram has 80 retained samples at B19372. All 80 contain both R1 and fp-416 and give them exactly the same value, including matching scalar IDs or zero. At B19373, all 79 samples containing both values also match. At B19299, all 80 paired R3/fp-416 samples match. The instruction counts remain 1,081 at B19372, 1,077 at B19373 and 942 at B19299. identity-evidence.json records the counts, two examples per site, retained-file hashes, BTF mappings and native instructions. These are sampled observations from the existing diagnostic, not new verdicts or an exhaustive trace.

B19372 is a full-width scalar spill reload. It already preserves the ID present in fp-416. Different IDs across distinct visits do not establish that the reload creates new IDs. Keeping that particular value in a register would retain an equality already represented in these samples.

## Source meaning

At P0x2a30, x10 is x14+24; B19299 reloads fp-416 before B19300 adds 24. P0x2a44 compares x14 with x8 and P0x2a4c compares x14 with x12. B19372-B19376 use fp-416 as the common current-node operand in those comparisons. P0x2900 and P0x2948 assign x14 from native memory reads; B18768, B18835, B19018 and B19021 include writes of that value to fp-416 associated with P0x2948. These mappings identify a native address value rather than a numeric iteration counter.

P0x3554 copies x14 to x12 and P0x3558 branches to P0x2a18. That path returns to P0xd50, whose P0xd54 copies x12 into x24 before P0xd5c computes x24+32 for further traversal reads. The next source value may therefore come from a different native address. A numeric induction bound or equality of successive native reads was not established. Assigning one identity to distinct source reads would require a source equality proof.

## Completion and continuation

The worktree was created at 36ec538dcc. All six achain6 patches were restored. Removing them in reverse order produced a clean tracked diff, confirming the reconstruction. The patches were restored again, whitespace checking passed, and wt.sh drop achain11 saved their diff and removed the worktree. There is no additional production change, generation job, load, guest or transfer server from this session. No new B exists for bsame or a verdict-index claim.

This completes the task prompt's measured-cause endpoint: the proposed fresh-ID spill-reload premise has direct contrary instruction evidence. The processing-limit refusal remains open; its sole cause has not been established. Start the next step from identity-evidence.json, /workspaces/kprog-raw/achain11/spill-map.json, P-disassembly.txt and audit_identity.py. Trace the source progress through P0x3544 (w22 -= w13), P0xd50 and P0x34d4 before choosing a numeric traversal representation; preserve all native reads and branch outcomes. Restore the original six ordered patches in a new task worktree for an implementation. Any changed B still requires generation, bsame comparison, one indexed load and a gain before landing.
