# Arm64 range cohort frame reduction

Named cohort: Tetragon 0/15 before and 0/15 after; Tracee 0/6 before and 0/6 after. The representatives are post-3JT6pR and post-7d0EC6. No new checker verdicts or claims were created.

Generation at 44d4b3c320 completed for both representatives. Each executable main section uses a 616-byte frame and the helper uses 24 bytes, for a rounded chain of 672 bytes. The objects differ from the retained refused objects at arange60 and were not loaded. previous-frame-evidence.json records the deepest instruction indices and object/context paths.

Candidate 205af34bb18552d3c48677675666d90e902d2e24 packs the complete four-bit tags while preserving a separate word for slot 38. Production header delta: 5 insertions, 14 deletions; freeze evidence: 1 insertion. It follows 19ceb00a96 and 44d4b3c320 in the arange64 worktree. It is committed and remains unlanded pending named-request improvement. The checker, kernel, source application and loader are unchanged.

The compiled C unit check uses the actual candidate macros. It passed capacities 1 through 512, every complete tag 0 through 15, and reads of every neighboring logical tag after each write. The existing runtime tag domain remains four bits. The candidate comparison, preparation, collection and server harnesses passed Python syntax checks. No timing or paper work was run.

Generation is running on CPUs 8-19 with two workers, each generation process under 6 GB. Guest loads are outside this limit. Raw data: /workspaces/kprog-raw/arange66/. Intermediate products: /var/tmp/kprog-tmp/arange66/. See result.md for the exact continuation. No production change has landed.
