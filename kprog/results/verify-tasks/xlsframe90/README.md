# Snapshot interval preservation

Candidate 0ca2f63939: Preserve snapshot intervals with 32-bit moves; includes saved a654d6a846 spill-layout chain.
Named request: Tracee post-LSEu4v. Before 0 accepted / 1 refused; after 0 accepted / 1 refused on landed source. Application totals belong to the census.
Outcome: changed B refused; one load; indexed. Candidate verdict: refused. Landed: False. Error: none.
B at a654d6a846 refused at B239283/P0x365d, processed 34139. B185071 LDD fp-488 retains interval 1..4095. B185072 AND32 -1 gives 0..4095; B185073 enters the zero arm and B185079 clears the saved tag nibble. B238950 reloads scalar payload and B239283 refuses its byte store. This evidence does not establish a genuine P semantic defect.
The new candidate uses equivalent MOV32 truncations in discriminator snapshots and paired scalar reloads. Nine value checks and the MIR emission check pass. Fourteen discriminator, fifteen numeric spill, fourteen frame-root and four integrated layout checks pass; undeclared integer input stays unproved. Previous rounded frame chain: 544 B (512+32); generation records the candidate frame chain before any landing.
Raw output: /workspaces/kprog-raw/xlsframe90. Verification driver identity is captured before each permitted first load. Generation alone has the 6 GB limit.
Exact next step: Read pipeline-status.json, generate.exit, gen/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v/gen.json, frames.log, bsame.log and summary.log. Finish only missing steps. Keep every indexed verdict without repeating claims or loads. On refusal map the new first B instruction to P; inspect MOV32 intervals and the rounded frame chain before the next change. Restore candidate 0ca2f63939 when needed.
Blockers: no landed acceptance gain.
