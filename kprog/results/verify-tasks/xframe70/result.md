Candidate commits (unlanded):
93e048f409 — Rebuild x86 comparison spills from unchanged scalar operands.
13c8580951 — Check unchanged operands between each predicate spill and reload.
2fba750ce3 — Trace comparison predicates through delayed scalar spills.
Nine focused tests pass. All measured cells338..345 are supported, including different bounds for reused cells338/339 and the delayed cell345 store.
Earlier candidate93e048f409 layout:880 ->808 bytes, rounded896 ->832;18 cells removed. This is retained-MIR layout evidence, not a new bytecode/checker result.
Final candidate generation PID280126 started21:44:01Z; expected finish around22:10Z on2026-12-05. Layout PID280128 is also running.
Raw output: /workspaces/kprog-raw/xframe70/; generation.exit, gen/*/gen.json, measurement.json, layout.exit.
Worktree: /var/tmp/kprog-worktrees/kprog-xframe70 at2fba750ce3; keep it for generation, then land or save/drop before3-hour TTL.
Tetragon named cohort0/33 ->0/33; retained application68/116 ->68/116.
Tracee named cohort0/19 ->0/19; retained application132/165 ->132/165.
No new checker verdict, claim or load. post-ule59I and post-vH7E0H were not regenerated.
Exact next step: read final measurement and generation exit; compare generated post-0s9h2j B to retained xframe67 B with bsame.py, then measure actual B chain. Same retains the prior verdict. Different and chain<=512 proceeds to vindex claim and one guest load outside generation memory limit. A larger chain records the remaining cause and saves/drops the candidate. Land only on a named-request gain.
Blocker: final generation and layout outputs are pending; earlier measured rounded chain832 exceeds512.
