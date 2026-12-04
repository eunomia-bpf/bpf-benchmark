# Source-fact receipt

Source b45e7a3e93: Tracee named cohort 5/8 -> 5/8 accepted; losses 0. Eight different B were loaded once each and recorded through the shared verdict index. Production changes: none. The task worktree was dropped after collecting the source evidence.

Next step: implement precise frame-disjoint destination provenance for the fixed map-pointer spill/reloads feeding the RDI writes in README.md, and carry the indexed initializer zero exits through the existing x86_stack_string_zero_tails transformation. Preserve the conservative outcome wherever provenance is unknown. Start from source-facts.py, its conservative and conditional logs, spill-evidence.txt, each remaining request's native-evidence.txt, after.B.txt and after.state.txt. The required source fact is a zero within the existing 64-byte source; no extra read, truncation or refusal is needed. The analysis also identifies memory-read arithmetic and disjoint RMW that currently discard zero facts.

post-6ZvgvX needs a separately established finite source bound for the kernel qword/local source. Its current first-refusal evidence remains recorded; no finite-zero assertion was established here.

All raw output: /workspaces/kprog-raw/xrangetr3/. No generation, load or analysis jobs remain. No retained task worktree. Blocker for acceptance of the two 64-byte requests: frame-disjoint provenance across later destination writes. The conditional analysis demonstrates the missing implication and is not a production change.

Compiler intermediates in /var/tmp/kprog-tmp/xrangetr3 were removed after collecting the B/P evidence. Retained B, native proof objects, contexts and logs remain on the PVC.
