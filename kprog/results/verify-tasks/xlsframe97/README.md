# Inlined recovered byte-copy frame

Candidate f47f805798 inlines the unchanged recovered byte-copy iterator, following restored candidate 73e8f7449c (d724e528c4). Production landing: False.
Named request: Tracee x86_kvm_corpus_20261201_143829_608812-post-LSEu4v. Before: 0 accepted / 1 refused. After on landed source: 0 accepted / 1 refused. x86 census baseline 299/385; application totals remain with census.
Outcome: changed B refused; one load; indexed. Candidate verdict: refused. Error: none. Frame: {'object': '/workspaces/kprog-raw/xlsframe97/gen/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v/trusted_x86.bpf.o', 'frames': {'.text': {'bytes': 0, 'rounded': 0}, 'kprobe/trusted': {'bytes': 504, 'rounded': 512}}, 'rounded_chain': 512}.
Predecessor B at d724e528c4 keeps its refusal at B300471/P0x46a2, processed 1442602, rounded frame chain 544 B. Its sole .text function is x86_sim_bpf_copy_scalar8_iter. No predecessor B reloaded.
Source edit: __noinline becomes __always_inline; body, memory access order, fault recovery, count and return value remain identical. Generation alone uses the 6 GB limit. Comparison and indexed claim precede any first load. Frames exceeding 512 B stop before a load.
Raw output: /workspaces/kprog-raw/xlsframe97. Verification driver identity is recorded for actual loads.
Exact next step: Read xlsframe97 frames.log and summary.log. Restore f47f805798 on current master if further work is required; preserve indexed verdicts. If the rounded chain exceeds 512 B, reduce caller slot demand before any load; otherwise address the newly measured first refusal with faithful native interval propagation.
Blockers: no landed acceptance gain.
Background: no task job remains after this pipeline finishes.
