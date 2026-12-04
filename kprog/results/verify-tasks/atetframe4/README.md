# arm64 Tetragon release-predicate frame result

Completed the offline frame-cause step for the sixteen named requests. Tetragon cohort accepted 0/16 before and 0/16 after; programs.tsv retains their earlier refused observations. Application-wide counts belong to the coordinator census. This step performed zero loads and zero claims.

Saved production commits:
- a48b988f9f Specialize arm64 helper stack position from reaching source states (cherry-pick of 4046a32205; +45/-2 in two files).
- 4e8bb405a5 Keep dynamic arm64 stack release predicates local (+9 in one file).

The second change adds an identity compiler barrier for dynamic stack positions in B's release operation. Source stack bytes, full pointer values and constant stack positions retain their existing representation. Its commit names the userspace-lowering sentence in kprog/docs/design.md. The candidate is saved at /workspaces/kprog-raw/worktrees-saved/kprog-atetframe4-20261204T191858Z.

| Request | Frame at 4046a32205 | Frame at 4e8bb405a5 | Baseline comparison |
| --- | ---: | ---: | --- |
| post-JJoagQ | 664 B | 664 B | different |
| post-BZEDvA | 664 B | 664 B | different |

The deepest cells at -664 are four-byte scalar copies: slot 512 from slot 500 for post-JJoagQ, and slot 517 from slot 505 for post-BZEDvA. Each of four deepest stores per representative has 225 reaching stores: 193 assign 1, and 32 assign 0. These are release-condition values carried through the source call paths. frame-evidence.json retains the exact machine stores, source-operation mapping and B indices; reaching-values.json records each reaching-store count. Full reaching-definition records remain in /workspaces/kprog-raw/atetframe4/reaching-flag-origins-*.json.

The driver completed two generation attempts per representative because committing the candidate changed its source identity during the first attempt. It retained both attempts. bsame.py reports the same B across attempts for each representative; generation-records.json retains both identities and comparison results. The second attempt records clean source commit 4e8bb405a549ad4a256439b09d5f8f14b7ea5bb5. Both distinct representative objects differ from their retained 4046a32205 objects. Every attempt retains its own object and generation record under /workspaces/kprog-raw/atetframe4/position/gen/. Four generations produced two distinct representative B objects.

Validation: Python syntax checks, git diff --check, successful generation of both representatives, executable-object frame measurements, bsame.py comparisons, and machine/source attribution. Existing compiler and kernel sources provided the generation and offline frame-layout tools. Zero tests were added.

Next: reduce the release-condition storage/lifetimes for the dynamic-SP helper paths at 0x1444 / 0x1494, beginning from saved 4046a32205 and this receipt's frame and reaching-value evidence. Start with kprog/arm64/micro-prog/generate_micro_sim_proofs.py, kprog/arm64/arm64_sim_local_bpf.h, kprog/verifier_shaping.py and the captured products under /var/tmp/kprog-tmp/atetframe4/position-captured/. Generate the two representatives for a changed lowering and compare their B; a fitting changed B then proceeds through the shared claim/load/add protocol. The other fourteen remain after representative gains.

Blocker to landing: both frames remain above 512 B. Background generation, capture, load and analysis jobs: none. The task worktree was saved and removed.
