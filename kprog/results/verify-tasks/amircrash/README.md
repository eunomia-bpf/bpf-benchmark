# arm64 object-emission diagnosis

The retained runs use source commit 08e52a5a54b5d7d475ef9697425cbedddba98b71
and verification-tool commit 7af777daa2130dff6b77289e410a0e3e1cdbb473.
This receipt records a completed diagnosis step with zero production lines
changed and zero new stock-verifier loads. B instruction index and processed
instruction count are unavailable because the failing object was never loaded.

| Request | Application | Retained before | Step result |
| --- | --- | --- | --- |
| post-RWetOk | tracee | atrrange12 object emission: signal 11 | Baseline generated in 146.1 s; inherited range candidate generated in 148.2 s |
| post-1Pr8DN | tracee | Census object emission: signal 11 | Inherited candidate generation: signal 11 after 84.8 s; assembly emitted successfully |
| post-NseALb | tetragon | aframe9 object emission failure in task assignment | Generation and loading remain for a later step |

## Instruction evidence

The census scan inspected 237 generation records and found one SIGSEGV record,
post-1Pr8DN, and nine other errors. Those records name their individual source
commits in census-generation-errors.json.

For post-1Pr8DN, before-MIR and ordered-MIR have identical SHA-256 values
(crash-backend-diagnostic.json). The ordering pass made no change to this
program. Its retained generation included the inherited 50-line halfword-range
candidate; a fresh current-master baseline for this request remains to be made.

Emitting assembly from that MIR completed with exit code 0. The assembly has
74 long edges to 20 distinct targets. LBB0_3316 and LBB0_3506 are referenced
by gotol instructions, with no matching label definitions. The corresponding
MIR blocks carry machine-block-address-taken and inlineasm-br-indirect-target,
and are explicit INLINEASM_BR destinations. The assembly comments still name
both blocks as address taken. missing-label-evidence.json retains numbered
instruction excerpts. The retained object-emission failure is signal 11 in
MCAssembler::layout. The missing symbols identify a compiler-emission problem
to investigate; this receipt makes no P-side refusal classification.

For post-RWetOk, both successful generations applied the same nine loop-exit
ordering changes. Its retained baseline assembly had 99 long edges and zero
undefined long-edge targets (baseline-assembly-labels.json).

## Counts

The table quotes the retained acensus2/load-index.json snapshot identified by
SHA-256 in diagnosis.json. It describes loaded programs in that snapshot;
it is not a new full-census result. This step added zero acceptances or refusals.

| Application | Accepted before | Accepted after | Retained refused |
| --- | ---: | ---: | ---: |
| bcc | 23 | 23 | 0 |
| cilium | 17 | 17 | 10 |
| katran | 1 | 1 | 0 |
| otel | 4 | 4 | 1 |
| tetragon | 45 | 45 | 58 |
| tracee | 46 | 46 | 11 |

## Handoff

The inherited worktree was dropped with wt.sh, preserving its candidate in
/workspaces/kprog-raw/worktrees-saved/kprog-amircrash-20261203T045537Z/
and /workspaces/kprog-raw/amircrash/inherited-range-candidate.patch.
Raw output and diagnostic scripts remain in /workspaces/kprog-raw/amircrash/.

Next: create a fresh task worktree at current master and establish the
post-1Pr8DN baseline without the inherited range candidate. Investigate why
the explicit INLINEASM_BR destinations lose their assembler labels through
the backend resume/emission path, preserving control flow and predicates.
Start from kprog/arm64/trusted_specializer.py:48-75,
kprog/x86/whole_word_spills.py:286, and missing-label-evidence.json.
The preserved intermediate inputs are
/var/tmp/kprog-tmp/amircrash-crash/captured/trusted_arm64.bpf.ordered.mir
and /var/tmp/kprog-tmp/amircrash-crash/crash.s.
Then generate new B for the named programs and obtain their individual stock
verifier results. post-NseALb also needs a current-source generation diagnosis.
