xtetlimit86: diagnostic and measured comparison-chain join evidence complete. No new lowering or landing.

Commits:
- fc9fea6e64 Restore bounded cursor candidates for comparison-state analysis (unlanded restoration: 9 production/authorization files; saved and dropped).
- 0e08305d29 Record comparison-chain CFG and retained-bytecode diagnostic handoff (11 receipt/evidence files; pushed).

Tetragon accepted 0/14 -> 0/14; refused 14/14 -> 14/14. Representatives accepted 0/2 -> 0/2. Other application counts retained. No generation, bsame comparison, ordinary load, claim or index add.

One retained-B diagnostic completed 08:51:29-08:56:12Z; driver and analysis exit0. Refused after 16,777,217 processed at B30808; frame496; total_states848861, peak4385, max_states_per_insn51. Original indexed refusal remains unchanged. Compressed capture: /workspaces/kprog-raw/xtetlimit86/diagnostic/full-state.log.gz (38048206 bytes). No jobs remain.

Measured region: B31128-B31133 / P0x1d2c-P0x1d30, each visited1730 times in the retained log window. Shared boolean result `(edi != 6) | (bpl ^ 1)` enters the generic native result-store dispatch. Incoming branch records: B30920/P0x1cfa=2840, B30888/P0x1cf5=1315, B30582/P0x20fd=3112, B31128/P0x1d2c=1276. At B31128, 33 captured combinations of fp-96/fp-104/fp-368/fp-400 survive after id normalization; fp-96/fp-104 carry 0/1/0x100000001/[0,1], fp-368 carries 5/6/u32, fp-400 carries 0/4/8/12/[8,15]. These are retained-window measurements. Evidence: diagnostic-summary.json, diagnostic-histogram.json, join-profile.json, native-cfg.json, predicate-chain.json in kprog/results/verify-tasks/xtetlimit86/.

Saved restoration: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit86-20261206T085532Z; task worktree removed.

Exact next step: restore fc9fea6e64 in a fresh wt.sh worktree. Prove the native-output-index and stack-alias facts for the carried slots and specialize the P0x1d1f-P0x1d30 boolean merge/result-store representation without changing full comparisons or native result stores, frame<=512. Generate two representatives, compare bsame, claim/load only changed B once, land on named gains, then cover remaining twelve. Do not recapture or ordinarily reload this retained B.

Blockers: none. The measured instruction and carried-state evidence satisfy this session's diagnostic stopping criterion.
