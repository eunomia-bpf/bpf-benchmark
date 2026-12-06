# Counted native word-copy lowering

Candidate d724e528c4 restores 6c7433821d private-spill discriminator identity and 2762fc0c72 counted native word copies. Production landing: False.
Named request: Tracee x86_kvm_corpus_20261201_143829_608812-post-LSEu4v.
Before Tracee: 0 accepted / 1 refused. After on landed source: 0 accepted / 1 refused. Candidate verdict: refused. Application totals remain with the census.
Outcome: changed B refused; one load; indexed. Error: none. Frame: {'object': '/workspaces/kprog-raw/xlsframe96/gen/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v/trusted_x86.bpf.o', 'frames': {'.text': {'bytes': 9, 'rounded': 32}, 'kprobe/trusted': {'bytes': 504, 'rounded': 512}}, 'rounded_chain': 544}.
Checks: 3 focused cases pass, including 16384 rendered-C differential cases across lengths 0..4095 and four overlapping-buffer offsets; 518 recovered-load-fault cases. Unproved entries, strides and bounds preserve the original lowering. Native memory accesses, arithmetic, comparisons, tails and fault dispatch remain in order. The native length clamp proves the loop has no 32-bit offset wrap.
The prior B at 06793ca298 retains its refusal at B568275/P0x4831, processed 16777217, rounded frame chain 544 B. No prior B was reloaded.
Raw output: /workspaces/kprog-raw/xlsframe96. Generation alone uses a 6 GB limit. bsame and indexed claim precede any first load. Verification driver identity is recorded for any load.
Exact next step: Restore saved d724e528c4 on current master. Read frames.log and summary.log, map the first refused instruction, and reduce the measured frame demand to a rounded chain <=512 B before generating a changed candidate. Preserve every indexed verdict; do not reload this B.
Blockers: no landed acceptance gain; rounded-frame target pending generated evidence.
Background: no task job remains after this pipeline finishes.
