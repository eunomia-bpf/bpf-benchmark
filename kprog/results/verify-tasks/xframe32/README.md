# Independent auxiliary tag words

Candidate 3c5d3d7a65663215d10c5164f5affb67bfd7a36f replaces packed tag updates with independent whole-word tag cells in kprog/verifier_range_shaping.h (+6/-15 production lines). The inline binding retains its whole-word storage interface. The four-bit tag values and pointer representative stores retain their semantics. tag-equivalence.log records 32,768 equivalent tag updates.

The inherited independent-scalar candidate e1ad3ead7a in xframe31 stopped during compilation because x86_sim_inline.h still referenced undeclared local tags. This candidate keeps the binding interface intact. Raw predecessor records remain at /workspaces/kprog-raw/xframe31/.

Named cohort counts (accepted/refused): tracee 0/18 to 0/18; tetragon 0/26 to 0/26. before.json and programs.tsv retain the source, B, log and cause for all 44 requests, including the twelve Tetragon requests added after xaddrtet. There were 0 actual new loads and 0 new acceptances in this pilot at this snapshot. Each completed decision records bsame comparison, index claim or retained reuse, verification source and verdict. Unchanged B retain their existing verdict without a load.

The two pilots are post-MtIuQx and post-6yvtCV. Candidate source has not landed unless result.md records a landing. The snapshot status and exact next step are in result.md and state.json. Native P, the checker, kernel and timing inputs have zero changes.
