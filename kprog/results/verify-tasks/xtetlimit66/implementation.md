# Boolean result-lifetime specialization

The candidate restores the saved xtetlimit64 lowering stack and folds the canonical four-lane Boolean AND/OR reduction. The matcher discovers addresses from native instruction structure. It checks the zero/one initializer, capped index range, first-index zero, the unique increment, Boolean publication provenance, stable mode spill/reloads, exact stack aliases, helper arguments, entry edges and dead temporary results. Missing premises retain ordinary lowering.

One u32 holds mode and accumulator. The original indexed publication executes before the fold update. The four final loads use its Boolean component; the native reduction tree and TEST remain. The source program, all other native stores, helpers and index operations retain their effects. The change belongs to design.md compilation pipeline step 2, faithful interpreter specialization before standard static checking.

The native-input matcher passes thirteen negative premise cases. The renderer comparison checks the actual split-function input and retains 2741 instruction blocks exactly. Initialization and publication gain scalar expressions; four final loads use the accumulator. The original publication is retained in its extended block.

B generated at cfa7443b15 equals the retained B at 3c17c36b19 under bsame.py. Its refusal remains recorded without another load. Production integration was then extended to the split-function input, with full-CFG local call entries checked. The corrected generation uses 9f281725ed, with later test-only commit 92a1d21114.

Raw generation, comparison, frame, claim and load files are under /workspaces/kprog-raw/xtetlimit66/. Each generated source identity and each B keeps its own record.
