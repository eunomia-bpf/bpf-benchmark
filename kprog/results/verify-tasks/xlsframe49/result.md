xlsframe49 recorded the source-proof advance and the remaining final-sum obligation.
Production commits: none. Receipt commit: 8342bfefdcd22311b85f01eb4d77d204a5892a5f Record paired scalar producer proofs and final sum obligations (0 production lines; 1100 receipt/script lines).
Tracee post-LSEu4v: before 0 accepted / 1 refused; after 0 accepted / 1 refused.
Retained xlsframe43 B: refused at B139065 after 9434 processed, verification source 7a8d11b55502d451e10b9d29558e1a1c09f3d059.
No B generation, comparison, claim, load or production landing.
Paired frontiers: 889 reads, 45364 paired store cases, no entry gaps or escaping cells.
Named .613 and .1401 reads: 133 pairs each.
All six original %1001 producer graphs close: stack-tag conditional values {0,96,352,793,4328}.
First operand conditional interval [0,4328]; second [-224,-80], values {-224,-192,-172,-88,-80}.
The 2541-node source graph has no open full-width producer. Both operands and all six producer subgraphs are acyclic.
The scalar add at %2490 uses 3976, proved by the paired %1847/%1848 phis and dominating true edge 1846->1849.
Checks passed for source identity, 45364 store pairs, graph closure, acyclicity, value sets and the guarded phi.
Blocker: final predecessor 60762 includes volatile %1270 when both operands have stack tag4; the other operand's non-stack values and joint path feasibility remain unproved. Individual conditional intervals do not prove the final sum equality or shift bounds.
Exact next step: build the joint predecessor-constrained tag/payload frontier for both operands at 60762 and 60769, resolve non-stack operand values and the both-stack-tag case, retain %1270 and the private %2 load, and establish full-width equality plus wrap and shift interval. Then replace, recolor, compile, bsame against xlsframe43 and claim/load a changed B once. A gain proceeds to frame_allocation integration, its own gen.py verdict and landing.
Raw evidence: /workspaces/kprog-raw/xlsframe49/.
Receipt: kprog/results/verify-tasks/xlsframe49/README.md.
No background jobs or pending claims remain.
Final provenance check: every numeric CFG-target line in the retained source is handled by the graph parser; zero omitted target lines.
