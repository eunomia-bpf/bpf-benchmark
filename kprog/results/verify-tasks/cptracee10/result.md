# Tracee storage-state measurements

Request post-3EJcuD, x86 Tracee copy/fill. This receipt records the completed cptracee9 capture, current candidate recovery and one pending diagnostic generation. Production changes landed: 0. New ordinary loads: 0. No new index claims.

B at c3570c071e9b665a471324fb9d0866654c207acf retains its indexed refusal at B140698 after 16,777,217 processed instructions, 141,209 instructions, 488 B frame. The completed capture contains 1,402,423 instruction visits and 1,859 distinct instructions. Its exit and analyze.exit are both 0. full-state.log is already compressed at /workspaces/kprog-raw/cptracee8/diagnostic-cptracee9/full-state.log.gz.

## Measured joins and P

| B | Captured instruction visits | fp-288 live bytes on entry | P mapping |
| --- | ---: | --- | --- |
| 139268 | 6533 | 0..3 | Clear sequence at P4438, JBE to P4451 |
| 139307 | 1089 | none | P443a, MOVZX EBX, word [R14+0x7d06] |
| 139533 | 2179 | 0..3 | P4488, ADD EBX, 3 |
| 139740 | 2179 | none | generated RBX addition of 2 |
| 139850 | 4358 | none | generated perf-event-output helper call |
| 140422 | 2178 | none | generated EAX self-test |
| 140698 | 1088 | none | P4556, ADD ECX, 5 |

The native addresses above refer to the retained trusted_x86.proof.o function, which starts at .text offset 0. The original request object's function starts at section offset 15712 and has a different linked layout. The source-line mappings come from the retained candidate's BTF.ext. This task uses its own candidate.dis; cptracee8/candidate.dis describes the earlier B.

Precision-walk snapshots are grouped by first_idx, the checkpoint location, separately from instruction visits. B139307 has 4,358 checkpoint snapshots with 1,090 distinct fp-288 pointer states before normalization of precision metadata. B139533 has 4,352 snapshots and 1,088 fp-288 states. B139850 has 6,537 snapshots and 1,090 fp-288 states. Examples are signal_data_map pointers with fixed offsets 6676 and 6674 and the same remaining interval 0..23799. The earlier last_idx aggregation is retained in raw output as a separate precision-walk measurement; it is not a checkpoint count.

At B139307 the fp-24 numeric contents remain 0x99999919999; the two printed forms differ only by the P precision marker. Numeric identity and reference ids are removed in checkpoint-states-normalized.json, while precision markers are retained explicitly. R9 at B139533 has two representations: signal_data_map pointer with fixed offset 10 and interval 0..27899, or a u32 scalar. fp-424 has upper interval bounds 4095 and 4094; fp-464 has lower interval bounds 0 and 1 with the same upper bound 4094. The recorded diversity identifies the repeated storage representations; it does not establish that each differing dead field is examined by state pruning.

Byte liveness covers both conditional successors, exact read/write widths and all reachable paths. At B139268 and B139533 the first low-word reads before a write are B140243 and B140605. The former loads u32 fp-288 before exit; the latter loads u32 fp-288 into R1. Bytes 4..7 have no first read. At B139307 no byte has a first read before a write. All 745 frame-address constructions in this B use fp-16 or fp-1; the per-pattern evidence is retained. Thus whole-cell clearing is justified at B139307, while the live low word at B139268 and B139533 must be preserved. The required next production change is to represent these distinct lifetimes in MIR without retaining a previous pointer representation in a dead cell.

## Candidate and pending job

Restored the c3570c071e candidate over current source 004e75dd52 in the task worktree. Conflicts were adjacent function insertions. Candidate bf6935aca4 preserves the current fold_zero_frame_storage, pack_byte_frame_storage and frame_allocation functions byte-for-byte; compilation of the Python source and whitespace checks pass. Candidate delta: 557 production insertions, 6 deletions, plus one freeze-ledger row. These are recovered transformations, not a newly implemented post-layout clear. The task worktree is /var/tmp/kprog-worktrees/kprog-cptracee10. It is retained for generation.

Generation driver PID 78160 started 2026-12-05T18:14:55Z. Expected finish about 2026-12-05T18:17:10Z, based on the retained 131-second generation. Only the generation process has the 6 GiB address-space limit, on CPUs 8-19. Output: /workspaces/kprog-raw/cptracee10/gen-x86/. Scratch: /var/tmp/kprog-tmp/cptracee10/x86/. Driver: /workspaces/kprog-raw/cptracee10/generate.sh. Completion markers: generate.exit, generate.end, bsame.txt and bsame.exit in that raw directory. The driver compares regenerated B against the retained cptracee8 B; it starts no guest and obtains no claim.

## Retained scope counts

| Application and scope | Before accepted/total | After accepted/total |
| --- | --- | --- |
| x86 Tracee copy/fill | 7/8 | 7/8 |
| x86 Tetragon copy/fill | 0/2 | 0/2 |
| arm64 Tracee copy/fill | 26/31 | 26/31 |
| arm64 Tetragon copy/fill | 0/2 | 0/2 |
| combined copy/fill | 33/43 | 33/43 |
| named request | 0/1 | 0/1 |

Counts are retained cptracee3/cptracee5 scope counts, not a new application-wide census.

Exact next step: inspect generate.exit and bsame.txt after driver completion. A same B retains the c3570c071e refusal with no load. Start from the retained worktree's kprog/verifier_shaping.py:reuse_frame_storage, automatic and frame_allocation, and the newly generated .before.mir/.packed.mir under the scratch path. Match the final fp-288 cell at B139307 to its MIR declarations and lifetime groups; implement dead-cell normalization there while preserving low bytes at B139268/B139533 and the 512 B bound. The production change has not been implemented in this session. Generate the changed B, compare it with the most recent retained B, and claim/load/add only a different unindexed B. Land only a gained acceptance with wt.sh land cptracee10; otherwise save with wt.sh drop after the job ends. Remove compiler intermediates when their diagnostic use ends. The current blocker is the retained processing-limit refusal and the missing MIR-level lifetime normalization. The generation driver is the sole pending task job.
