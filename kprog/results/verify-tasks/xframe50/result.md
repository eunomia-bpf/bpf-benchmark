# Auxiliary frame byte ranges

Candidate 8a720d46a6a48ee411303e8034f49fdae18b2baf retains saved 217692fee6 at current master in /var/tmp/kprog-worktrees/kprog-xframe50. It has 173 production additions and 47 deletions, plus two freeze-open rows. It is committed in the task worktree and has not landed. Design sentence: specialize the faithful ISA interpreter and submit the generated program to the standard checker.

Retained B generated at 217692fee6:
- Tracee post-MtIuQx: frame 640 B; direct-byte CFG liveness peak 581 B; entry-live bytes 252; peak at instruction block 273436 exit.
- Tetragon post-6yvtCV: frame 728 B; direct-byte CFG liveness peak 668 B; entry-live bytes 392; peak before instruction 1145017 at offset -712, width 8.
- Access-width counts and exact entry-live offsets are in the two *-object-bytes.json files. object-bytes.py reads the retained executable sections, forms instruction CFG blocks, and uses byte writes as kills and byte reads as uses. These are syntactic CFG liveness measurements over direct R10 accesses.

Both direct-byte peaks exceed 512 B. Narrow access widths alone do not remove this measured CFG pressure. Entry-value provenance still needs the MIR witnesses. The saved header declares tagged pointer representatives without an initializer; classification of individual entry-live cells as source values or conditionally initialized temporaries is pending.

Validation: 32 storage paths preserve read and volatile sequences; 16 definition-web paths preserve reads. The byte analyzer fixture checks that a 4-byte partial write leaves the upper four bytes live on entry before an 8-byte read and identifies the defining-read block. Python compilation and diff checks pass.

Scoped accepted counts: Tracee 0/1 -> 0/1; Tetragon 0/1 -> 0/1. Zero loads and zero production landings. Cohort-wide counts were not regenerated.

Generation PID 678145, started 2026-12-05T09:23:36Z; expected finish about 2026-12-05T09:55:00Z from prior pilot durations. /workspaces/kprog-raw/xframe50/generate.log, generate.exit and gen/*/gen.json retain progress and status. Two workers, CPUs 8-11, 6 GB per generation process. MIR is retained under /var/tmp/kprog-tmp/xframe50/*/generated/. No load or analysis job remains running. Keep the task worktree while generation runs; its three-hour TTL started approximately 2026-12-05T09:15Z.

Exact next step once generate.exit exists: from /var/tmp/kprog-worktrees/kprog-xframe50 run:
python3 /workspaces/kprog-raw/xframe50/byte-pressure.py /var/tmp/kprog-tmp/xframe50/*/generated/trusted_x86.bpf.packed.mir
Inspect per-cell read/write ranges, entry-read witnesses and store operands in /workspaces/kprog-raw/xframe50/*-byte-pressure.json. Begin source inspection at split_frame_webs and reuse_frame_storage in kprog/verifier_shaping.py and X86_SIM_L_SV_DECLARE in kprog/verifier_range_shaping.h. Derive a storage change only after identifying the entry-live source values and tag-guarded representatives.

Then run python3 /workspaces/kprog-raw/xframe50/measure.py gen for frame sizes and bsame against retained xframe48 B. The prepared python3 /workspaces/kprog-raw/xframe50/load-pilots.py gen gates frames above 512 B, compares against the latest verdict-index B, claims changed B and records one load; run outside the generation memory limit. It is prepared and not invoked. Land only on a named-pilot acceptance, then cover the still-unaccepted frame cohort. If no storage change is supported, commit the cell evidence and drop the candidate with wt.sh.

Blocker at handoff: generation has not yet produced MIR, so source provenance, a new storage change, new-B comparison and any eligible first load remain pending. This session ends under COMMON.md's no-wait rule. The retained-B byte analysis is complete.
