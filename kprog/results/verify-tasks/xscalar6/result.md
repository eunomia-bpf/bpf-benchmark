Completed step: sorted all 88 retained scalar-access refusals by native instruction kind and diagnosed the shared native-stack map-pointer provenance loss in 14 Tetragon requests. No production change, generation or load occurred. All 88 retain their refused verdicts.

Counts before -> retained after, accepted/named: cilium 0/5 -> 0/5; otel 0/2 -> 0/2; tetragon 0/15 -> 0/15; tracee 0/66 -> 0/66.

Exact next step: create the fresh xscalar6 worktree and preserve B's saved map-value pointer across P's [rsp+0xb0] save/reload for the 14 Tetragon requests. Start from this directory's README.md and inventory.tsv, then /workspaces/kprog-raw/xscalar6/tetragon-provenance.json and classify.py. Relevant source: kprog/verifier_shaping.py; kprog/x86/micro-prog/generate_micro_sim_proofs.py (native-stack value-cell selection); kprog/x86/x86_sim_local_bpf.h (value cells and helper/copy invalidation).

Next validation: regenerate affected B from that worktree; bsame.py comparison against retained B; one load per changed B; record gains and later refusals using the actual verification-tool commit. Candidate implementation and loading remain outstanding. No operational blocker.
