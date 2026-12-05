# xlimit40 measured cause

Source evidence: a2447bcd18639fa1a8d325a4246b2694e64a0ca7; 614,393 captured instruction visits over 8,914 instructions in the retained 1,073,741,823-byte diagnostic.

- B155748: 5269 visits; 155748: (54) w6 &= 1; source /var/tmp/kprog-worktrees/kprog-xlimit38/kprog/x86/verifier_shaping.h:78.
- B155749: 5267 visits; 155749: (56) if w6 != 0x0 goto pc+1; source /var/tmp/kprog-worktrees/kprog-xlimit38/kprog/x86/verifier_shaping.h:78.
- B155766: 4981 visits; 155766: (bf) r1 = r10; source /var/tmp/kprog-worktrees/kprog-xlimit38/kprog/x86/verifier_shaping.h:82.
- B155767: 4981 visits; 155767: (07) r1 += -16; source /var/tmp/kprog-worktrees/kprog-xlimit38/kprog/x86/verifier_shaping.h:78.

B155748 samples carry R6=0 and R6=1 with distinct iterator reference IDs, including 1089590 and 1089638. B155766 carries R1=fp0 and R10=fp0; B155767 carries R1=fp-16. The different reference IDs do not establish different pointer offsets.

The instructions map to the numeric byte-copy iterator in x86_sim_bpf_copy_scalar8_iter. Its 17 P call sites are in trace_exec_binprm at native-helpers.h:250: 0x17be, 0x1abc, 0x1be5, 0x1d2a, 0x1e6e, 0x1f97, 0x20c0, 0x21e9, 0x2312, 0x243b, 0x2564, 0x268d, 0x27b6, 0x28df, 0x2a0c, 0x2b4b, 0x31b5.

Candidate 0c70977698 replaces the bpf_for condition/cleanup expansion with explicit next, unsigned range, and destroy operations. The recovered byte read, ordered store, early zero exit and encoded count/last-byte result remain. The saved candidate also carries the unsigned bounds/count representation. The candidate will receive its own verdict.
