# xlimit41 result

Candidate 702db31722 (production +45/-18, evidence-open rows +2) is preserved and not landed. Tracee post-g3rXmG: 0 accepted / 1 refused before and after. B differs from xlimit40 and its single new stock-checker load is indexed as refused at B147331 / P 0x2bc0, processed 16,777,217. Main/helper frames 440/16 B; rounded chain 480 B. Other applications unchanged, zero generation and loads.

The requested capture and historical comparison are complete. Recurrent caller saved-result interval distinctions at fp-40/fp-368 persist across helper candidates, while callee bound remains 0..4094. See evidence.json and README.md.

Exact next step: create the next task worktree from current master and restore saved candidate 702db31722. Start with /workspaces/kprog-raw/xlimit41/call-contexts.json, caller-mapping.json, map-caller.py, refusal-mapping.json, cause.md, and the saved production files kprog/x86/verifier_shaping.h and kprog/verifier_shaping.py. Follow the value saved by native mov [rsp+8],rax at P 0x2ac9 (and 0x2986/0x285d/0x2734/0x260b) through the generator stack-store and scalar-width propagation; prove which caller distinctions are semantically required and reduce unnecessary ones. The slot-store mapping is lexical; establish actual reaching definitions before changing it. Generate the named request only, compare against /workspaces/kprog-raw/xlimit41/gen/x86_kvm_corpus_20261201_143829_608812-post-g3rXmG/trusted_x86.bpf.o with bsame.py, claim, and load a different B once.

No jobs remain running. Capture PID 1065127 and driver PID 1072920 have ended. Worktree dropped; save receipt: saved /workspaces/kprog-raw/worktrees-saved/kprog-xlimit41-20261205T163942Z
removed /var/tmp/kprog-worktrees/kprog-xlimit41
