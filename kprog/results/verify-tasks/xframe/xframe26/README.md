# X86 auxiliary-frame continuation

Snapshot 2026-12-04T07:07:10.419317+00:00. Candidate `a3195240865e76956cdeb0dddf8815ef364d6765` remains in `/var/tmp/kprog-worktrees/kprog-xframe`. This continuation changed no production source and landed no production change. Its exact +10/-1 candidate patch and technical commit message are retained in `candidate.patch` and `candidate-commit.txt`. The candidate follows design verification step 2: specialize the faithful interpreter to P and compile B for the standard checker.

The named cohort is 67 requests. The predecessor's 66-row list omitted post-Sx01ES. `all-requests.tsv` adds its exact nine-column request row from `kprog/results/verify-tasks/xclang/load-requests.tsv`; the corresponding post-6o79DM row matches the predecessor's row. `extra-baseline.json` preserves all eight added Tracee baselines, including both stock-checker refusals from receipt b4844a1734 (B generated at c9064c1097). `added-source-inputs.json` hashes those eight native inputs and metadata files.

| Application / named cohort | Landed before A / R / E | Landed after A / R / E | Candidate A / R / E / pending |
| --- | --- | --- | --- |
| tetragon | 14 / 36 / 1 | 14 / 36 / 1 | 0 / 16 / 0 / 35 |
| tracee | 0 / 16 / 0 | 0 / 16 / 0 | 0 / 0 / 0 / 16 |

A means accepted, R refused and E generation error. Landed counts retain their recorded verdicts; candidate counts describe only B generated entirely at the candidate commit. Application-wide counts belong to the coordinator census. `programs.tsv` keeps per-request source identities, B paths and next first-error summaries. Source-transition attempts remain separate.

Candidate completion is 16/67. This continuation completed 2 additional candidate verdicts, including 1 first load(s); `continuation-delta.json` records them. Post-6yvtCV differs from its retained B and its first load refuses at B1, R10 offset -744, after two processed instructions; post-A3LRBC reuses that indexed verdict. The inherited controller has 2 recorded first load(s) of B generated entirely at this candidate. The post-5K7kE9 candidate refusal is at B1, R10 offset -696, after two processed instructions. Equivalent B/context results reuse the retained verdict through bsame and the shared verdict index. No accepted control has a candidate verdict yet unless shown in `programs.tsv`; its retained acceptance remains recorded.

The inherited post-6o79DM generation error used older source 38325a1ea1, before the landed compiler-stack adjustment 2aab85ff5c. It does not replace the later xclang refusal. The current candidate's wrapper differs from master by that resource adjustment; both frame-shaping production paths also have concurrent master changes. Preserve source identities while generation is active. Verification source commit is `508fd438b146880fc4b7de0b44b8087745cb7257`. The inherited host checks remain in `lifetimes24-tests.log`. Standard checker and frozen native input are unchanged. No performance run occurred.

A read-only lookup for post-ZxiWE9 found no retained matching B/context verdict; its bsame comparison, exact context and lookup result are in `lookup-ready/`. No index claim or additional load was made by that check. Its first load remains queued behind the existing loader memory gate.

Raw queues and first-load records remain under `/workspaces/kprog-raw/xframe23/`; this continuation's corrected cohort, baselines and snapshot scripts are under `/workspaces/kprog-raw/xframe26/`. `result.md` gives the exact next step, active PIDs and worktree deadline.
