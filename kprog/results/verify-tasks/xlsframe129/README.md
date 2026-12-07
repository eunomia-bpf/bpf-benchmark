Tracee post-LSEu4v native pointer reload

Candidate af31b50f7133e49c536cbdd5791406b1c01696b0 continues saved candidate a7838ae922. Its first refusal at B18990 maps to P0x38df, mov WORD PTR [rdi],ax. The address originates at P0x38bd, mov rax,[rsp+0x18]. Every incoming native state records cell -240 with tag mask 64 (map-value pointer). The lowering selects the existing saved-pointer arm for an agreed aligned allocated map-value cell and preserves its payload, raw read and native type. Mixed and missing proofs retain both arms.

Validation: twelve focused tests pass, including compiled differential checks of pointer payload and type.
Counts before -> after on landed source: named Tracee cohort 0/1 -> 1/1; recorded x86 census 299/385 -> 300/385. Other application counts are unchanged; no census was run.
Outcome: changed B accepted; one load; indexed. Verdict: accepted.
Rounded frame chain: 352 bytes. Production landed: True. Error: none.
Checker summary: /workspaces/kprog-raw/xlsframe129/verdicts/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v.log.gz	accepted	B-		processed=3757413	stack=344

Exact next step: Continue the census on landed source.
Blockers: none.
Background: pipeline finished; no task job remains. Raw evidence: /workspaces/kprog-raw/xlsframe129.
