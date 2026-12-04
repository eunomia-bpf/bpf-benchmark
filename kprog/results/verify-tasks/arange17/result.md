# Landed gain and next step

Cohort acceptance counts: Tetragon 0/31 to 0/31; Tracee 2/13 to 3/13. post-DVhNxO at candidate 6c2ab2d0ae is accepted, with 788783 processed instructions and stack depth 328. post-DtnFwf remains refused across its three newly observed B, each recorded separately. Every observation was claimed and durably added to the verdict index. Four distinct B were loaded once each; no accepted request was regenerated or reloaded.

Production candidates: 6c2ab2d0ae (scalar copy dispatch), d3637b39bd (raw ABI copy dispatch with exact fault choice), 0a50e1c360 (native maximum for numeric fill iteration). Combined production diff: 87 inserted / 4 removed lines in three existing files; no production test or configuration files added. Landed commit identities are recorded in landing.json.

Exact next step: continue post-DtnFwf only. At 0a50e1c360 the stock checker reaches B28307, bpf_iter_num_destroy, with 16777217 processed instructions and stack depth 320. Start with mapping19.json, records19.json, programs.tsv, verifier-summary19.tsv and kprog/formal/c/VerifierLoopShaping.h lines 42-60. The nearest generated native block is P0x2810; inspect the full inline-source chain before selecting the next representation change. P0xe5c has a proven fill maximum of 4095, retained in native-fill-bound17.json. No P-side semantic refusal has been proved; preserve the remaining refusal and continue the compiler-state investigation.

The accepted post-DVhNxO, post-BCcnzN and post-j1Jnx6 retain their verdicts with zero further generation or load. Other cohort requests retain the predecessor receipt. Raw artifacts: /workspaces/kprog-raw/arange14/; generation19.log, gen19/, records19.json, contexts19/, verdicts19/, and disassembly18.txt. Scratch generated source for the next step: /var/tmp/kprog-tmp/arange14/sources19/.

Generation and all Spark loads finished; the task guest powered down. No background generation or load PID, pending verdict claim, or expected finish time remains. The blocker for the remaining request is stock-checker processing-state growth, not a proved semantic refusal. No timing run occurred.
