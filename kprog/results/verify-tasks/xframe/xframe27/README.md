# xframe27 frame-storage continuation

Snapshot 2026-12-04T07:32:27.749129+00:00. Named cohort: 69 requests. Source candidate `27e287835af67af3e970b8bf74b44745728928df` changes one declaration in `kprog/verifier_range_shaping.h`: packed stack-value tag words use volatile storage. Native P and the stock checker have no changes. The candidate has not landed. Shared master at the snapshot: `2b78ecd6137ab015fd0c1b9c9c3a664edc15acd8`.

The inherited candidate `a3195240865e76956cdeb0dddf8815ef364d6765` completed 16 refusals out of its former 67-request list with zero acceptance gains. The completed table is retained at `/workspaces/kprog-raw/xframe27/inherited-receipt/programs.tsv` and in the xframe26 receipt. The inherited roots 3534143, 3548538, 3639541 and their task helpers were stopped by exact PID; `stopped-processes.json` names all 13 processes. `wt.sh drop xframe` saved the candidate under `/workspaces/kprog-raw/worktrees-saved/kprog-xframe-20261204T071040Z/` and removed that worktree at 07:10 UTC.

The former 67-request list omitted the prompt additions post-LSEu4v and post-XxEgoz. `all-requests.tsv` includes both, for 69 named requests. Their latest retained refusals stay attached to their original B and sources. The fourteen retained Tetragon acceptances remain recorded without regeneration or load in this continuation.

| Application | Baseline accepted | Baseline refused | Baseline generation error | Retained acceptances | Candidate accepted | Candidate refused | Candidate pending |
|---|---:|---:|---:|---:|---:|---:|---:|
| tetragon | 14 | 36 | 1 | 14 | 0 | 0 | 37 |
| tracee | 0 | 18 | 0 | 0 | 0 | 0 | 18 |

`programs.tsv` separates the recorded baseline, inherited candidate state and this candidate's own results. Counts cover the named cohort. Pending states are not checker verdicts. The first post-6yvtCV generation ended with a compiler allocation failure at the 1.9 GB process limit after 225.6 s; its gen.json and log remain alongside the subsequent isolated generation with a 3.7 GB address-space limit. Every generation and guest is serialized to remain within 4 GB aggregate task memory after the initial two 1.9 GB generation jobs.

Raw output: `/workspaces/kprog-raw/xframe27/`. New B is compared with the latest retained B using bsame, then vindex claim authorizes its first load or reuses/defer its existing record. Each actual verdict is added to vindex. `verify-source.json` names the verification-tool commit and hashes used for loads once the loader starts. The controller exit state is `running`. No acceptance gain is claimed at this snapshot.
