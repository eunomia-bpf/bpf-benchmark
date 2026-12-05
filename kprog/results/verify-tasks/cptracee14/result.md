# Result and exact next step

Named x86 Tracee cohort: post-3EJcuD accepted 0/1 before and 0/1 after. Production changes landed: zero. Final candidate generation succeeded; executable B is identical to the indexed refusal at ecfd38c48c, so no additional load was performed.

Saved worktree: /workspaces/kprog-raw/worktrees-saved/kprog-cptracee14-20261205T194549Z. Candidate commits remain f3bc92ad05, ecfd38c48c, and 558638fe48. Restore these in a fresh task worktree for the next interval problem.

The context reload and rounded frame work reached the stock checker: entry/helper frames 456+16 B, rounded 480+32=512 B. The next refusal remains B127453 / P0x46a6, a byte store to bufs with checker index 16385 and possible offset 32768 in a 32768-byte value. The source path instead masks R8D to 4095 at P0x412b, preserves it along P0x413a -> P0x4673, tests it for zero, and uses count minus one at P0x468e. Its source byte-copy index is <=4093. The place where lowering loses that interval is the remaining blocker.

Start with continuation-evidence.json, refusal-window.txt, refusal-mapping.txt, and the saved candidates. Inspect kprog/verifier_shaping.py (x86_copy_iterator_bound and x86_countdown_branches), kprog/x86/verifier_shaping.h, and the register/tag storage lowering around this copy path. Establish why the proven native count interval is absent from the checker path, then preserve that value interval without changing source behavior. No semantic classification of the source path has been made.

Generate only this request after a source change, compare its executable B to /workspaces/kprog-raw/cptracee14/gen-active/x86_kvm_corpus_20261201_143829_608812-post-3EJcuD/trusted_x86.bpf.o, and stop at same or retained/busy claims. A different unindexed B receives one claim/load/add cycle using the candidate verification source. Land only upon the named request gaining ordinary static acceptance.

Generation PID 144902 is finished. No background PID or expected finish time remains. Logs, objects, comparison results, scripts and verdict records remain in /workspaces/kprog-raw/cptracee14/. The diagnostic script record-source-bound.py can be reused on newly generated compiler intermediates.
