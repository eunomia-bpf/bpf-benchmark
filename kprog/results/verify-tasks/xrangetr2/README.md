# Tracee unsigned cursor joins

Production landed: 46aeb68fbef087d421aa864bc85d561112171c01. Generated candidate source: a65bca27ce0717abb4013b42aad9cc463110208c. Production change: +46/-1 lines in verifier_shaping.py and x86/micro-prog/generate_micro_sim_proofs.py.

Design.md compilation step 2 specializes the faithful interpreter to P for the stock checker. The matched single-entry sequence compares a zero-extended 16-bit cursor with 27901, conditionally stores 27900, and joins at MOVZX. The representation preserves the native comparison flags, conditional word store, final zero-extension and byte-copy accesses while carrying the bounded scalar through the join. The matcher rejects additional entries into the folded region.

| Application and named cohort | Before accepted | After accepted | Accepted losses |
|---|---:|---:|---:|
| Tracee | 1/8 | 5/8 | 0 |

post-9DzzgJ, post-AbkoOn, post-MvJzrl and post-nSmuIH gained acceptance. post-wupDSy remains accepted. These are task counts; application-wide counts belong to the coordinator's census.

Eight changed B each received one claim, one first load and one durable verdict. current-vindex.jsonl has eight successful reservations and eight recorded verdicts. census-comparisons.tsv compares all eight B with the fixed 252f7ed982 census; programs.tsv compares each with the latest retained predecessor from xrangetr. Eight native P proof objects compare byte for byte with their retained predecessors. The source-fact tests cover one matching sequence, nine boundary/control-flow exclusions and all 65536 cursor values.

The verification files are those at generated source a65bca27ce0717abb4013b42aad9cc463110208c; their most recent kprog/verify change is 508fd438b146880fc4b7de0b44b8087745cb7257. current-verification-identity.json records their hashes plus the loader and kernel hashes. current/ names the generation phase: its first two outputs were produced at 324a0087bf; the remaining six stable outputs were produced at a65bca27ce0717abb4013b42aad9cc463110208c. The generator retained initial attempts for three requests when the source commit changed, then generated their stable outputs. Initial attempts remain under /workspaces/kprog-raw/xrangetr2/current/*/attempt-1/; their B received no load. Early and final checking cover seven requests and the last request respectively, with shared decision records preventing repeat loads.

The remaining refusals are recorded in causes.md, the state excerpts, B source records and native P excerpts. Full logs, contexts and hashes accompany each verdict. Raw objects remain in /workspaces/kprog-raw/xrangetr2/current/. The task worktree was removed by wt.sh land. No background jobs remain.
