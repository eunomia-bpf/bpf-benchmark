# aframe57 result

Receipt already pushed: 59967fe6396d9b9180da3666d9d30f00104f3d03; final instruction evidence is in kprog/results/verify-tasks/aframe57/.
Tracee named cohort: 0/1 accepted before, 0/1 after. Six completed checker refusals and one loader error are retained across batch-001..007. No regeneration and zero loads occurred in this session. Batch-007 was recovered and its refusal durably recorded in the shared verdict index.

Latest B: 8ecbca9c9a, post-TNNfTY, B49528, processed 16777217, max_states_per_insn 147, total_states 980025, peak_states 17407, stack 480+16 B. It maps to native 0x28d8: ldr x14, [x13, #8], generated source line 58618. The checker limit remains the blocker; the stop does not establish a semantic refusal.

The aframe54 worktree was saved and removed using wt.sh drop. Saved state: /workspaces/kprog-raw/worktrees-saved/kprog-aframe54-20261205T070103Z. candidate-commits.txt preserves all 12 inherited production commit IDs, 061f0e8778..8ecbca9c9a; none landed. No production changes were added in this session.

Exact next step: create the next task worktree with wt.sh, restore the saved aframe54 candidate commits using the saved commit list/bundle, and reduce pointer/tag state lifetimes in the lowering of the load at native 0x28d8. Start from kprog/arm64/arm64_sim_local_bpf.h (ARM64_SIM_L_LOAD_STEP and ARM64_SIM_L_MEM_READ_INTO), kprog/arm64/micro-prog/generate_micro_sim_proofs.py, and kprog/x86/micro-prog/verifier_shaping.py. Read source-window.txt, refusal-window.txt and checker-window.txt in this receipt before editing. Generate only post-TNNfTY from its existing requests.tsv, compare with /workspaces/kprog-raw/aframe54/gen-numeric-tail/arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY/trusted_arm64.bpf.o using bsame.py, and use vindex claim/add for each different B. Land only after acceptance gain.

Raw input and previous outputs: /workspaces/kprog-raw/aframe54/. New retained instruction evidence: /workspaces/kprog-raw/aframe57/. Source reconstruction intermediates remain only in /var/tmp/kprog-tmp/aframe57/. No generation or load process was started by this session; no outstanding load reservation remains for batch-007. Spark1 aframe56 driver.rc records zero. No expected finish time is pending for this session.
