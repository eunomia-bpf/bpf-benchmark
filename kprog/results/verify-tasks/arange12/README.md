# Arm64 range continuation

| Application | Requests | Accepted before | Accepted after |
| --- | ---: | ---: | ---: |
| Tetragon | 31 | 0 | 0 |
| Tracee | 13 | 2 | 2 |

The inherited candidate was generated for post-7Jk1zZ and post-JJoagQ. The verdict index retained both refusals without another load. The narrower candidate keeps the existing W-index guard and its widened address in one zero-extended 64-bit scalar. It passed 2,621,760 value, flags, branch, address and tag checks. The inherited private-word analysis passed 12 cases. The two new B were compared with bsame.py, claimed, loaded once each, and recorded in the shared verdict index. They remain refused at stack stores -608 and -616. Source snapshots, request contexts, comparisons and logs are named in records.json and summary.json.

The completed Tracee comparisons retained post-BCcnzN and post-j1Jnx6 as accepted, and post-X3O2c5 and post-dAr0f5 as refused. The widened-guard pattern matches neither accepted Tracee request. The copy-tail relationship at post-3JT6pR remains unresolved. A P-side cause has not been established.

Production changes landed: 0. The candidate is retained in candidate.patch; its worktree was dropped and saved. Raw output is under /workspaces/kprog-raw/arange11, with first-load archives under /workspaces/kprog-raw/arange9. The load tool commit was 508fd438b146880fc4b7de0b44b8087745cb7257. The Spark transport required a complete replacement archive after truncation; debug sections alone were removed from transfer copies and both B copies compared same with bsame.py before their loads.
