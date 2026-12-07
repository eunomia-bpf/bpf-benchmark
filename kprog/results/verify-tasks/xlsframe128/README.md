Tracee post-LSEu4v proven scalar recovery type

Candidate a7838ae922c03efeb02d31a8a0022ebe73ab12cd continues saved candidate f3f65beaf3. The predecessor was refused at B208126 after 16777217 processed instructions, following B205435 / 16777217 at P0x293f. BTF source line 11014 maps the new stop to P0x2a55, mov r8,[rdi]. The native incoming address is scalar. The new lowering selects the unchanged scalar recovery arm directly for unanimous incoming scalar types. Read width, helper, zero-on-fault behavior and destination write stay faithful to P. Other incoming types retain the normal memory arm.

Validation: ten focused tests pass. The extracted scalar recovery body matches the predecessor exactly. Native context evidence confirms selection at P0x2a55 and P0x2a58.
Counts before -> after on landed source: named Tracee cohort 0/1 -> 0/1; recorded x86 census 299/385 -> 299/385. Other application counts are unchanged; no census was run.
Outcome: changed B refused; one load; indexed. Verdict: refused.
Rounded frame chain: 352 bytes. Production landed: False. Error: none.
Checker summary: /workspaces/kprog-raw/xlsframe128/verdicts/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v.log.gz	refused	B18990	R1 invalid mem access 'scalar'	processed=4309	stack=336

Exact next step: Map the first-load stopping instruction through retained BTF/native proof, keep its indexed verdict, and preserve the next established native value or type. Do not reload this B.
Blockers: no landed acceptance gain.
Background: pipeline finished; no task job remains. Raw evidence: /workspaces/kprog-raw/xlsframe128.
