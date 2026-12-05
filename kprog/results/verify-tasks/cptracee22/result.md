Completed cptracee22: bounded map-copy lowering and first verdict.
Production candidates (unlanded):
- bbadea72a7 Preserve proven x86 copy counts through packed-register lowering (631 additions, 13 deletions; restores 8a3bd10954 plus 569132241a).
- 95f3aaff68 Preserve bounded map-copy loops with numeric iteration (21 additions, 1 deletion).
Tracee named request post-3EJcuD: before 0/1 accepted; after 0/1. Whole-application census was not run.
Mapped retained B120558-B120563 to native P0x3feb, the RDI+R11 byte store. Matcher already handles its bounded count; map sources retain the original loop because existing numeric iteration covers scalar sources only.
Candidate adds ordered numeric iteration for the proven map-to-map case, preserving count, byte, next-register, flags and overlapping-copy behavior. 144 emitted-C differential cases pass.
Restored baseline bsame: same, no reload. Candidate generation: success in 110.9 seconds; bsame different; vindex claim reserved (exit 1); indexed first load refused at B120657 after 16,777,217 processed instructions; stack 464+16. Verification source: 95f3aaff688e52253fc61b602c1c551ce196589c. Refusal BTF maps to native P0x40b4, LEA EAX,[RSI-1].
Disposition: candidates saved with wt.sh drop cptracee22; no production landing. Receipt: kprog/results/verify-tasks/cptracee22/README.md. Raw: /workspaces/kprog-raw/cptracee22/.
Next: restore bbadea72a7 and 95f3aaff68 in a fresh task worktree; capture this B once with xlsframe13's state-log runner as a diagnostic beside its indexed refusal. Map remaining visits through candidate C/BTF and change the measured count/map-offset operation; regenerate only post-3EJcuD, compare, claim and load a different B once.
Blocker: stock checker processing limit. No background jobs remain.
Cleanup: selected C/MIR evidence retained; task scratch removed; raw data kept.
