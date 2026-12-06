Tracee post-LSEu4v: before 0 accepted / 1 refused; after 0 / 1.
Candidate commits saved, not landed:
7879b26224 Restore private discriminator and immutable-frame candidates.
88cc73555d Recover paired private scalar reloads with reaching equality.
b3c93507af Read scalar-array ownership from module declarations.
1487915718 Include paired reload analysis in generation source manifest.
7791d28193 Remove unused reload root bookkeeping.
Diagnostic B: refused at B691102 / bb.49252 / P0x15f1 after 11,309 processed; rounded chain 512 B. Retained verdict, no reload.
Full gen.py B: different from diagnostic and xlsframe43; reserved claim, one load, refusal indexed at B561274 after 16,777,217 processed. Measured rounded chain 544 B. Verification source 7791d28193; source identity transition 1487915718 to 7791d28193 recorded.
Saved candidates: /workspaces/kprog-raw/worktrees-saved/kprog-xlsframe70-20261206T071648Z. Worktree removed, compiler scratch removed, no background jobs.
Next: restore saved candidates; replace diagnostic numeric lifetime/payload/byte/discriminator choices with dataflow; trace cursor bounds from the native copy loop through its tail and paired reloads. Regenerate with gen.py, compare retained B, load a changed unindexed B once.
Blockers: production layout integration remains incomplete; production B reaches the processing limit and measures a 544 B rounded chain. Diagnostic cursor has maximum 0xffffffff despite native copy length bounded to 4095; instruction evidence is retained.
Receipt: kprog/results/verify-tasks/xlsframe70/README.md.
