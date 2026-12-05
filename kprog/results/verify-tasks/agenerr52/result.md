Candidate b0039036233281508ee561bdf2b1b2325e840e4f — Preserve disjoint arm64 stack tags with fixed slot updates — remains unlanded and saved at /workspaces/kprog-raw/worktrees-saved/kprog-agenerr51-20261205T210651Z.

Tracee named cohort: 2/3 accepted before, 2/3 after. post-BYpc61 and post-JKA8lH retain acceptance without regeneration or reload. post-xKDiTz's changed B at b003903623 was refused at B21268 after 16,777,217 processed instructions; stack 272 bytes. Pipeline generation, comparison, reserved claim, single load and indexed add completed. This task generated and loaded nothing.

Instruction evidence: B21265/B21266/B21267 map through matching BTF source lines to P0x3b44/P0x3b48/P0x3b4c. B21268 reloads fp-176 before B21270's unsigned bound comparison, corresponding to P0x3b50/P0x3b54. Evidence and summary are committed under kprog/results/verify-tasks/agenerr52/.

Worktree agenerr51 was saved and dropped. Server PID 221422 and generation/collector PIDs 221423/221424 were already absent; no signal sent and no background jobs remain.

Exact next step: restore the saved candidate in a fresh task worktree, run the permitted once-per-B processing-limit state diagnostic for this indexed B (no ordinary verdict reload), and measure state growth around P0x3b44–P0x3b54 and preceding paths before changing lowering. Blocker to landing: recorded processing-limit refusal.
