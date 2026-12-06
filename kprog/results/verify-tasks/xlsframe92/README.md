# Private spill discriminator preservation

Candidate 06793ca298: Retain discriminator identity through private spill chains; includes the saved 0ca2f63939 scalar-layout chain.
Named request: Tracee post-LSEu4v (x86_kvm_corpus_20261201_143829_608812-post-LSEu4v).
Before Tracee: 0 accepted / 1 refused. After on landed source: 0 accepted / 1 refused. Candidate verdict: pending. Application totals belong to the census.
Outcome: generation dispatched. Landed: False. Error: none.
B at 0ca2f63939 refused at B474765/P0x778e (inc BYTE PTR [r13+0x0]), processed 1366997. Rounded frame chain: 544 B (512+32). Its single load was indexed by xlsframe90; this task summarized the saved log with vlog.py and did not reclaim or reload it.
The source tag flows from array offset376 at B310646 through fp-272 and fp-264. B474334 takes tag 1; B474540 reloads an unconstrained tag and B474542 takes tag 4. B474765 reaches stack-base plus event-data pointer addition. Instruction evidence establishes a lowering representation issue and no genuine source semantic defect.
The candidate follows discriminator demand through canonical private spill stores and loads, and protects demanded full-width snapshots during narrowing. Four targeted spill/narrowing checks pass; the saved subsets pass: numeric 15, frame-root 14, discriminator 14, integrated layout 4. Missing declaration stays unproved. Source values and branches are unchanged.
Raw output: /workspaces/kprog-raw/xlsframe92. Generation alone has the 6 GB limit. New B is compared with the retained B before any permitted first load; load driver identity is recorded. Candidate frame: pending.
Exact next step: After pipeline completion read pipeline-status.json, frames.log, bsame.log, claim.log and summary.log. Finish only missing steps; do not repeat a claim or load. This pipeline lands a named acceptance with rounded chain <=512 B, otherwise saves and drops its task worktree.
Blockers: no landed acceptance gain.
Background: pipeline PID 92471, generate PID 92474. Generation is expected about 16 minutes after dispatch, then comparison, frame analysis and any permitted first load. See pipeline-status.json timestamp. Worktree TTL: 3 hours from creation around 14:27 UTC.
