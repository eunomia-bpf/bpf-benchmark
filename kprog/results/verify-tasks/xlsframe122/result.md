Tracee post-LSEu4v scalar copy-result merge

Candidate 939827e048755e57a8f76f1e5d02c48a43173931: continue b936e3aadf on current master; initialize the packed copy result to zero and keep it live before the handled test. Native byte-copy values, memory accesses and fallback behavior stay equivalent.
Retained cause: B at b936e3aadf skipped the copy on the unhandled edge, then reloaded private handled storage. The checker allowed that flag to be one; the undefined result used R8's event_data_map pointer at B486613. Every return inside x86_sim_bpf_copy_bytes is a packed scalar or zero. The missing definition is the caller's unhandled edge.
Focused validation: 15 source tests passed, including ordered byte-copy values, zero/fault/overlap cases, request intervals and fixed stack lowering.

Counts: named Tracee cohort before 0/1 accepted; after on landed source 0/1. Recorded x86 census baseline 299/385; whole-application counts belong to the census.
Outcome: changed B refused; one load; indexed. Verdict: refused. Frame: {'object': '/workspaces/kprog-raw/xlsframe122/gen/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v/trusted_x86.bpf.o', 'frames': {'.text': {'bytes': 0, 'rounded': 0}, 'kprobe/trusted': {'bytes': 512, 'rounded': 512}}, 'rounded_chain': 512}.
Production landed: False. Error: none.
Checker summary: /workspaces/kprog-raw/xlsframe122/verdicts/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v.log.gz	refused	B383991	BPF program is too large. Processed 16777217 insn	processed=16777217	stack=512

Exact next step: Read pipeline-status.json, summary.log and the first-load verdict. If refused, map the first refusal to generated source and address that measured instruction. If no B was produced or loaded, correct the recorded failure and resume that unfinished step. Do not regenerate or reload an indexed B.
Blockers: no landed acceptance gain.
Background: pipeline finished; no task job remains. Raw evidence: /workspaces/kprog-raw/xlsframe122.
