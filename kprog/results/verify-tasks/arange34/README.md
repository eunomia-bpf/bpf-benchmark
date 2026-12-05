# Arm64 source interval receipt

The retained 21-request cohort has Tetragon 0/15 accepted and Tracee 0/6 accepted before and after this step. Every request retains its B, generating commit, verifier commit, log and first-refusal instruction in retained-cohort.tsv. The candidate's two B at 312d7e2761 retain their additional B13001 refusals in candidate-verdicts.tsv. Baseline causes are fourteen Tetragon stack-frame refusals, one Tetragon scalar-copy argument-type refusal, five Tracee interval refusals and one Tracee function-info count refusal.

The restored packing candidate had the same complete transitive generation-input identities as the retained candidate for post-3JT6pR and post-7d0EC6. gen.py reused both retained artifacts. bsame.py compared each reused B with its retained B and reported same. Shared verdict-index lookups returned the retained refused verdicts. There were zero new compiler runs, zero new load claims and zero new loads. The retained loads used verifier commit c65d03ba6587a59916d4e33853e8757c12664b10.

The B13001 byte load corresponds to P 0xd90. source-interval.md records the instruction evidence: the inlined loop maintains q=M+R across separate pointer and remaining-count stack slots, and the final byte copy uses L=4096-R for positive R. A byte index i<L therefore gives R+i<=4095. The retained checker has independent pointer and index intervals whose sum has upper bound 8183. The source bound depends on their cross-loop relation.

There is no new production commit and no acceptance gain. The restored candidate and its task-specific freeze row were archived by wt.sh drop in /workspaces/kprog-raw/worktrees-saved/kprog-arange34-20261205T093929Z. No background generation or load remains running.

Evidence archive: instruction windows for all 21 retained causes, selected P instructions, complete input-identity comparisons, bytecode comparisons, index lookup results and the source reconstruction recipe. Raw retained artifacts and diagnostics are under /workspaces/kprog-raw/arange34/ and the earlier paths recorded in the TSV files.
