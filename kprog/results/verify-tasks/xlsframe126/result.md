Tracee post-LSEu4v unsigned copy-position interval

Candidate afb28a73408214ff5de122451a04645b2a7a6c96 continues 939827e048 on current master. The measured copy loop's signed-nonnegative and unsigned-upper predicate is represented by one unsigned interval. Its bound is at most 4095, so negative signed positions convert above the bound. Native reads, writes, zero-byte exit, count and cleanup keep their semantics.

The completed predecessor capture recorded 518404 visits across 38143 B instructions. Its three largest source regions are verifier_shaping.h (26191), VerifierLoopShaping.h (15955), and x86_mem_access.h (9568). The largest native loop regions are P0x1b37..0x724a (405841), P0x32d9..0x7220 (392119), and P0x349a..0x7252 (390283); these intervals overlap and are not additive.
At leading head B329399, R1 had 72 reported textual forms. Separating iterator-reference metadata leaves R1=0 and R1=1, each observed 72 times, across 36 reference sets. Reference identity is retained in the checker; it is not an extra scalar value. The candidate canonicalizes the equivalent range predicate, not those reference IDs.
Focused validation: 15 tests passed, including 735 native-reference comparisons of ordered bytes, faults, overlap and exits, and exactly one iterator initialization/destruction per call.

Counts before -> after on landed source: named Tracee cohort 0/1 -> 0/1; recorded x86 census 299/385 -> 299/385. No application-wide census was run.
Outcome: changed B refused; one load; indexed. Verdict: refused.
Rounded frame chain: 512 bytes. Production landed: False. Error: none.
Checker summary: /workspaces/kprog-raw/xlsframe126/verdicts/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v.log.gz	refused	B205435	BPF program is too large. Processed 16777217 insn	processed=16777217	stack=504

Exact next step: Read pipeline-status.json, summary.log and the first-load verdict. If refused, map the first refusal to generated source and address that measured instruction. If no B was produced or loaded, correct the recorded failure and resume that unfinished step. Do not regenerate or reload an indexed B.
Blockers: no landed acceptance gain.
Background: pipeline finished; no task job remains. Raw evidence: /workspaces/kprog-raw/xlsframe126.
