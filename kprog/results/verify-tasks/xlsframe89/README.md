# Zero-tested private spill identities

Candidate a654d6a846: Preserve zero-tested private spill identities across control flow; includes saved fe79f859db spill-layout chain.
Named request: Tracee post-LSEu4v. Before 0 accepted / 1 refused; after 0 accepted / 1 refused on landed source. Application totals belong to the census.
Outcome: generation dispatched. Candidate verdict: pending. Landed: False. Error: none.
B at fe79f859db refused at B239373/P0x365d, processed 34145. P stores byte 0x12 at rcx+rax+0x89. B185112 reloads an alias discriminator from scalar-array offset 456 as an unconstrained u32; B185113 takes its zero arm and clears saved pointer metadata. B239040 reloads the saved stack payload as scalar; its tag is zero. The index retains 137..32136. Rounded frame chain: 544 B (512+32). This evidence does not establish a genuine P semantic defect.
The new candidate retains full-width snapshots for zero-tested reloads through copies and low-byte masks. Runtime values, branches and source accesses stay the same. Focused checks pass: 14 discriminator, 15 numeric spill, 14 frame-root, 4 integrated layout; undeclared integer input stays unproved.
Raw output: /workspaces/kprog-raw/xlsframe89. Verification driver identity is captured before any load. Generation alone has the 6 GB limit.
Exact next step: Read pipeline-status.json, generate.exit, gen/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v/gen.json, frames.log, bsame.log and summary.log. Complete only missing work, retaining indexed verdicts. On refusal map the first B instruction to P and inspect zero-test snapshot counts and rounded frames before another lowering change. Restore candidate a654d6a846 from the saved chain when needed.
Blockers: no landed acceptance gain.
Background pipeline PID 48149. Generation PID 48151. Expected completion around 2026-12-06T14:10Z.
