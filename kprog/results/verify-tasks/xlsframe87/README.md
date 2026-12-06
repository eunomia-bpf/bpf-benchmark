# Frame discriminator propagation

Candidate fe79f859db: Preserve low-byte frame discriminators across control-flow edges; includes saved e9cb255977 private spill-layout chain.
Named request: Tracee post-LSEu4v. Before 0 accepted / 1 refused; after 0 accepted / 1 refused. Full application counts belong to the census.
Outcome: generation dispatched. Candidate verdict: pending. Landed: False. Error: none.
Retained B at e9cb255977 refused at B86117/P0x8f8, processed 4948. P instruction: movzx eax,BYTE PTR [rax+0x40]. Its zero tag is stored at B83570 in scalar-array offset 32 and reloaded at B85812 with range 0..2^32-1. B86113 masks it, B86114 can take STACK tag 4, and B86117 adds the unbounded R6 to the arena pointer. Rounded frame chain is 544 B (512+32). This diagnostic establishes no genuine P semantic defect.
The candidate follows low-byte discriminator copies and masks across CFG edges, preserves their existing full-width frame snapshots, and clears caller-saved facts at calls. Source values and runtime branches remain as written. No new runtime checks. Focused checks: 8 CFG discriminator, 4 integrated layout, 15 numeric spill, 14 frame-root cases pass, and an undeclared integer input remains unproved.
Source and checker evidence: instruction-evidence.json; new verification-source-identity.json records exact driver commits and hashes before a load. Generation uses the task worktree and a 6 GB limit; guest loads run outside that limit.
Raw output: /workspaces/kprog-raw/xlsframe87.
Exact next step: Read pipeline-status.json, generate.exit, gen/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v/gen.json, frames.log, bsame.log and summary.log. Complete only a missing step; reuse indexed verdicts. If refused, map its first B instruction to P and check the new frame and discriminator counts before the next lowering change. Restore candidate fe79f859db from the saved worktree chain when needed.
Blockers: no landed acceptance gain.
Background pipeline PID 233266. Expected completion around 2026-12-06T13:18Z; generation PID is in generate.pid.
