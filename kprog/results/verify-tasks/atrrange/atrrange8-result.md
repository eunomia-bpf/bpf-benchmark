# atrrange8 result

Completed one diagnosis: post-RWetOk's retained B65012 store maps exactly to original P 0xaba2c. P limits the low-16-bit offset to 31999; B retains 65535. Four edges enter directly at proof 0xe18, so the saved candidate's adjacent-LDRH matcher skips the guard.

Production commits: none. New generation/load counts: 0 / 0. Historical Tracee baseline: 62 accepted / 154 with P, 92 refused, 15 without P. Full application and 21-request group after counts were not measured. post-RWetOk retains the atrrange7 refusal at B65012 with 1044313 processed instructions.

Next session: read kprog/results/verify-tasks/atrrange/atrrange8-diagnosis.json and atrrange8-map-retained.py alongside atrrange7-candidate.patch. Create the next task worktree and express the joined truncated-slice comparison using its equivalent low-16-bit bound, sharing that masked scalar with the UXTH address while preserving the original full register and NZCV. Start in kprog/arm64/micro-prog/generate_micro_sim_proofs.py and kprog/arm64/arm64_sim_local_bpf.h. Generate newly revised post-RWetOk B and load it once using kprog/verify. The post-r9Lp3W include failure remains for its next generation.

Raw evidence: /workspaces/kprog-raw/atrrange/atrrange8/. Retained load utility source: 7af777daa2130dff6b77289e410a0e3e1cdbb473. No execution blocker occurred; the remaining blocker is the recorded range translation defect. This short step ends at the diagnosis boundary.
