Copy/fill frame storage, round 94

Production candidates remain unlanded in /var/tmp/kprog-worktrees/kprog-copyhelper94:
- 4924ace1d7 Recover width-preserving frame storage candidate (source through 82152e4f11 applied to current master).
- 3ef5394fca End full-width helper output lifetimes at their definitions.
- 29c24ce75f Remove unreferenced private cells after scalar reconstruction.

Measured frames: recovered width candidate 528 bytes; full-width helper definition 520 bytes; removing unreferenced private cell 361 gives 512 bytes. The historical 82152e4f11 measurement remains 520 bytes. These measurements belong to their respective source configurations. The recovered B's executable stack offsets reach 512 bytes.

The recovered candidate's post-packing interference graph has a 66-cell clique, including slot 358. A recorded edge witness is block 7639, STD killed $r0, %stack.358, 0, with slot 364 live. Saturation ordering retained 66 colors. The slot-358-only exit-boundary diagnostic applied zero splits and measured 528 bytes; an additional reuse pass measured 528 bytes. No boundary changes were retained.

The existing lifetime analysis treated an eight-byte helper-113 destination as preserving its old contents. The helper fills the entire requested destination on success and clears it on error (vendor/linux-framework/include/linux/bpf.h:3381). Modeling that full definition reduces storage before coloring. Its post-packing graph has 64 colors and a 64-cell clique. One further eight-byte declaration, cell 361, has zero references after scalar reconstruction; pruning it measures 512 bytes. Nineteen focused cases pass: four storage-color, five scalar-region, five helper-output lifetime, and five unused-cell cases.

Baseline verdicts at source and verification-tool commit 4924ace1d7: both requests remain refused. Each differs from its round92 retained B. Their new B compare same to each other. post-fg2gAp reserved index key e7321eb1c07c596d264e55dc8f9a8f7b5d4efa29205ea9c8b8830470b44e822a and received one first load; post-vGBOlO reused its indexed refusal with zero loads. First refusal: B576511, R2 max value is outside of the allowed memory range; processed 1,655,327 instructions. The log and contexts are retained. Earlier verdicts remain with their original B and commits.

Retained counts before -> after (round93 basis; no new census): named x86 Tetragon 0/2 -> 0/2; copy/fill cohort 33/43 -> 33/43; x86 Tracee 7/8 -> 7/8; x86 Tetragon 0/2 -> 0/2; arm64 Tracee 26/31 -> 26/31; arm64 Tetragon 0/2 -> 0/2.

Pending: final source 29c24ce75f generates both named requests using its own kprog/verify/gen.py, under a per-generation 6 GB limit. Pipeline PID 177690, /workspaces/kprog-raw/copyhelper94/final-pipeline.sh, writes final-generation.exit, final-load-0.exit and final-load-1.exit. Generation outputs: /workspaces/kprog-raw/copyhelper94/final-gen/. Comparisons, claims and loads: /workspaces/kprog-raw/copyhelper94/final-loads/. Guest loads run outside the generation memory limit. The pipeline compares with the most recent retained round94 baseline B and stops at retained, same or busy without loading. The integrated committed-source frame measurement is PID 177787 and writes final-frame.json and final-measure.exit. Expected completion by 2026-12-06T00:46Z; this is an estimate.

Exact next step: read final-frame.json, final-generation.exit and both final-load exit files. Use vlog.py on any newly indexed log, recording only verdict, processed count and first refusal index. If the named requests gain acceptance, land the existing candidate with wt.sh land copyhelper94 and update this receipt with the landed source/verification-tool commit and counts. If they remain refused, retain their indexed verdicts, save and drop the worktree with wt.sh drop copyhelper94, and identify the first remaining instruction as the next task. A busy claim waits for its owner. Do not regenerate or reload any accepted or identical retained B. Finish or drop this worktree before its 3-hour TTL (created around 00:21Z).

Cleanup: removed 21 compiler products totaling 719,861,440 bytes from completed diagnostic and cancelled-generation scratch directories. Preserved three scratch records under /workspaces/kprog-raw/copyhelper94/scratch-records/; all B objects, checker logs, results and evidence remain on /workspaces. cleanup.json lists the removed products. The helper-only generation was stopped before claims or loads when the final unused cell was found. The final pipeline and its inputs remain intact.

Blocker to landing: final candidate verdicts are pending. The session ends with only background compilation and validation remaining.
