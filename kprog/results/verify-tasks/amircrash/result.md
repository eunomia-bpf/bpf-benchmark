Completed step: identify missing long-jump labels in post-1Pr8DN.
Production changes: 0. New verifier loads: 0. No P-side classification.
Receipt: kprog/results/verify-tasks/amircrash/README.md and diagnosis.json.
Next: create a fresh task worktree at current master; generate post-1Pr8DN
without the inherited halfword-range candidate and diagnose label retention
for explicit INLINEASM_BR targets LBB0_3316 and LBB0_3506.
Start from kprog/arm64/trusted_specializer.py:48-75,
kprog/x86/whole_word_spills.py:286 and missing-label-evidence.json.
Preserved MIR: /var/tmp/kprog-tmp/amircrash-crash/captured/trusted_arm64.bpf.ordered.mir
Assembly: /var/tmp/kprog-tmp/amircrash-crash/crash.s
Candidate: /workspaces/kprog-raw/amircrash/inherited-range-candidate.patch
Dropped worktree saved at /workspaces/kprog-raw/worktrees-saved/kprog-amircrash-20261203T045537Z.
post-RWetOk generated both baseline and inherited candidate; no new load.
post-NseALb remains to be generated on current source.
Blocker: object emission for post-1Pr8DN still ends in MCAssembler::layout;
its ordering step is an identity, and assembly has two undefined long targets.
