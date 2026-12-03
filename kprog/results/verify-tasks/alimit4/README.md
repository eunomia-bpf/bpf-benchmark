# Bounded map fill continuation

Tracee named cohort: 1/15 accepted before, 1/15 after; zero gains and zero accepted programs lost. No production change landed. The candidate was saved and the inherited worktree dropped.

The candidate uses a standard numeric iterator for map fills whose full length is proven at compile time to be at most 4096 bytes. It keeps every byte write, the total length, final alias-tag retirement and helper clobbers. The saved patch includes the preceding fixed-copy candidate. The design basis is design.md: a faithful interpreter with stock eBPF safety analysis.

This continuation generated post-DdXTqg, post-MK9IhI and post-tOqwks. bsame.py retained the accepted const1 verdict for equivalent post-MK9IhI and a prior refused verdict for equivalent post-tOqwks. Changed post-DdXTqg B was loaded once on spark1: refused at B19144 after 16777217 processed instructions, stack 304. Source evidence places this stack-tag write around P0x2980-P0x298c, beyond the earlier P0xc68 and P0xd38 memset tag loops. The remaining cause is an unresolved B-side state-convergence problem.

Semantic checks passed: 4101 fill cases (bytes, surrounding bytes, tags and clobbers), 4097 fixed-copy exit/fault cases (bytes, access counts, registers and flags), and six alternate-entry cases retaining the original translation. Individual candidate verdicts remain separate in load-summary.tsv and load-records.tar.gz. Other named-request instruction evidence is in evidence/batch*/. A new whole-application census was not run.

Raw objects, generation and logs: /workspaces/kprog-raw/alimit2/. Candidate base and verification commit are recorded in alimit4-base.txt and alimit4-verify-commit.txt. bound2-comparison.json records the pre-load comparisons. alimit4-drop.txt names the saved worktree.
