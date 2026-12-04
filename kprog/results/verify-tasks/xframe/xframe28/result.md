# Exact next step

The xframe28 no-gain closeout is complete. The worktree xframe27 was saved at /workspaces/kprog-raw/worktrees-saved/kprog-xframe27-20261204T074904Z and removed; no production change landed. There are no active task processes, pending loads or expected background finish time.

Start a new task worktree from current master through coordinator/wt.sh. Read frame-causes.tsv and select its 31 'stack frame > 512 B' rows. The other 24 refusing requests already have their next first conditions recorded; their existing verdicts remain in the table. Preserve the 14 landed acceptances.

The next implementation starts at kprog/verifier_range_shaping.h (named representative declaration/clear at lines 41 and 62 on the inherited source), and kprog/verifier_shaping.py reuse_frame_storage/automatic (lines 753 and 844). Recreate only the compiler intermediates needed to map post-MtIuQx's B1 zero store and post-6yvtCV's B0 context spill to machine frame cells; historical-frame-objects.tsv and historical-frame-source.json provide the earlier before/packed object totals. The current candidate has no retained MIR: generation cleaned its intermediates. Use a distinct, semantics-preserving reduction of simultaneously live frame storage before generating a new B.

The tested volatile packed-tag-word candidate 27e287835af67af3e970b8bf74b44745728928df refused all three pilots. The earlier tag-guarded lifetime candidate a3195240865e76956cdeb0dddf8815ef364d6765 completed 16 refusals without gains in the inherited receipt. Those completed runs remain recorded; identical B reuses the retained verdict. Compare each newly changed B with bsame, claim its request context in vindex, load once and add the resulting verdict. Land only an acceptance gain with no named retained acceptance lost.

Continuation inputs: frame-causes.tsv, candidate-programs.tsv, the three post-*.json decision files, verify-source.json, and the saved worktree path above. No credential, transport or running-process blocker remains. The technical blocker is reducing the auxiliary frame below 512 bytes while preserving types and value semantics.
