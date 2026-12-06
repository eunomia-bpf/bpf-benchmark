# xrest8 / xrest9: measured x86 frame and destination-relation causes

Candidate `efa9e3427e76ced05b38f93b0417903c933c2942` applies the existing private-frame rematerialization and lifetime reuse before x86 allocation. Six focused cases passed. The two requested programs generated successfully from this candidate. Both canonical comparisons against their most recent request objects reported different bytecode. The candidate gained zero acceptances and was saved and dropped with `wt.sh drop xrest8`; it was not landed. The saved commit and patch are under `/workspaces/kprog-raw/worktrees-saved/kprog-xrest8-20261206T182131Z/`.

| Request | Application | Before | Candidate verdict | Claim | Actual loads |
| --- | --- | --- | --- | --- | --- |
| post-jFjsww | Tracee | refused | refused, retained indexed equivalent | 0 retained | 0 |
| post-8wjan3 | Tracee | refused | refused | 1 reserved, then added | 1 |

The generation, comparison, claim and load records were completed in xrest8. The xrest9 continuation read those records and added frame-width and lifetime diagnosis; it generated zero objects, made zero claims and performed zero loads. No accepted request was generated or loaded. `decisions.json` keeps the source identity, bytecode comparison, indexed verdict and checker summaries. `artifact-manifest.json` identifies the retained objects, contexts and logs. Verification identity is retained under `/workspaces/kprog-raw/xrest8/post-{jFjsww,8wjan3}/verification-identity.json`.

## Measured frame cause

For post-jFjsww the three metadata representations produced entry/helper frame sizes 648/16, 552/16 and 568/16 bytes. The generator selected the final representation. Seven final spills extend below fp-512, at offsets -520 through -568. The indexed equivalent bytecode is refused at B1, processed=2, for an entry stack write at fp-536. The private-cell lifetime graph has 66 cells, all with interference degree 65; maximum live-in count is 63 and live-out count is 64. Eighteen cells lack a full reaching definition in the conservative machine analysis and keep their original storage. There are no eight-byte spills accessed solely through word operations. The existing zero-folding and scalar-narrowing passes each find zero further reductions. The existing rematerialization/reuse passes find zero changes in the selected post-jFjsww representation. These are generator frame obstructions; the checker does not reach the separately recorded native string boundary.

## Measured destination-relation cause

For post-8wjan3 the candidate entry frame is 376 bytes; thirteen frame-root values rematerialize and one private cell reuses storage. Its changed bytecode is refused at B78335, processed=27664, for the destination access interval. The native guard at P0x215f/P0x2163/P0x216a keeps the low-word cursor-plus-count result at most 32000. The generated address representation independently admits cursor 32000 and copy index 392 with constant offset 137 and an eight-byte write: exclusive end 32537 for a 32536-byte value. The sum relation is still absent from that address representation. The separate native source boundary at P0x2190 remains recorded, but this candidate's first refusal is the generator destination relation.

## Counts and continuation

Named requests: Tracee 0/2 -> 0/2. Retained 22-request cohort: Cilium 0/5 -> 0/5; OTel 1/2 -> 1/2; Tracee 2/15 -> 2/15; total 3/22 -> 3/22. These are cohort counts, not a new application census. Prior verdicts remain attached to their bytecode and commits.

Exact next step: in a fresh task worktree on master, preserve the native low-word cursor-plus-count SSA value across its guard and destination construction at P0x215f through P0x2194, with the original wrap behavior and source operations. For post-jFjsww, shorten typed private-state live ranges before LLVM register allocation; the measured clique prevents the existing post-allocation reuse pass from reducing its selected frame. Generate only these still-refused requests, compare against the retained candidate objects, claim and load each different bytecode once, and land only on a named acceptance gain. Genuine native boundary refusals remain refusals.

No background PID or task worktree remains. Rebuildable compiler intermediates under `/var/tmp/kprog-tmp/xrest8` are removed after retaining the objects, logs and measured evidence on `/workspaces`. No timing or paper work was performed.
