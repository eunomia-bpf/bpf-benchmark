Tracee post-LSEu4v fixed-stack live scalar word

Candidate f3f65beaf326d33a7cb484956bbf424456d44a55 continues saved candidate afb28a73408214ff5de122451a04645b2a7a6c96 on current master. The predecessor was refused at B205435 after 16777217 processed instructions, stack 504 B and rounded chain 512 B. BTF maps that instruction to the raw fixed-stack read at -248 for P0x293f, mov rdi,[rsp+0x10]. The native effect analysis proves the upper word unobserved before redefinition. The candidate writes the live low scalar word in the raw-cell arm, retaining full pointer values, tags, read order and the saved-scalar arm. No type or interval error was reported at the predecessor stopping instruction.

Focused validation: eight fixed-stack tests pass, including compiled reference comparisons across scalar and pointer classes and instruction-effect liveness across both control-flow successors.
Counts before -> after on landed source: named Tracee cohort 0/1 -> 0/1; recorded x86 census 299/385 -> 299/385. Other application counts are unchanged; no census was run.
Outcome: changed B refused; one load; indexed. Verdict: refused.
Rounded frame chain: 512 bytes. Production landed: False. Error: none.
Checker summary: /workspaces/kprog-raw/xlsframe127/verdicts/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v.log.gz	refused	B208126	BPF program is too large. Processed 16777217 insn	processed=16777217	stack=504

Exact next step: Read the first-load summary and map the newly reported instruction to P using BTF and retained generated source. Keep the indexed verdict and address the measured native value without another load of this B.
Blockers: no landed acceptance gain.
Background: pipeline finished; no task job remains. Raw evidence: /workspaces/kprog-raw/xlsframe127.
