# Next session

Completed one candidate batch: 17 generated, 17 canonically different from retained xrange2 B, each loaded once. Named accepted counts remain Tracee 0/15 and Tetragon 0/2. Candidate 1bc27b4b6a is saved, not landed. Production delta is +57/-1 across two files. Verification-tool commit is c6db3ef927932077af2c9cbe7b9507c483d222f9.

Exact next step: preserve the effective address provenance of the unit-scale indexed store at post-GZE1UT P0x1eb4 in pass 2, so its map write retains the saved [rsp+8] RBP fact. The base RCX is scalar and the index R14 is an event_data_map pointer; current store metadata uses only the base tag and clears the caller's saved facts. The later refusal is B38060 / P0x1f86, processed 45096. P remains frozen.

Start from current-clear-mapping.txt, current-tag-clear.txt, current-destination.txt, post-GZE1UT.provenance-P.txt, native-mapping.tsv and inventory.tsv here, plus /workspaces/kprog-raw/xrange3/post-GZE1UT.mapping.json. Read kprog/x86/x86_sim_local_bpf.h X86_SIM_L_EXEC_STORE and X86_SIM_L_STORE_ADDR_TAGGED_OFFSET, and kprog/verifier_range_shaping.h saved-cell metadata. The ready-to-apply affine patch is candidate.patch here. Master already contains 63ebdd6692, the separate copy/fill caller-fact fix; do not reapply it.

Generate the affected six from the next task worktree after its change and compare against /workspaces/kprog-raw/xrange3/gen/ with bsame.py before any load. Keep every retained verdict for an identical B. The other eleven requests still need their individual cause classifications. No external blocker was encountered; acceptance is blocked by the recorded B-side provenance loss. No production change landed in this session.
