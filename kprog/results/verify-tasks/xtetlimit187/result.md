xtetlimit187: requested affine-state implementation is unfinished; no production landing.

Restored unlanded candidates on master 39ad3c4a8e:
6b2cdb1613 Reapply saved cursor and count lowering candidate
ea53ee53bd Reapply native end-position factoring
253f3687a3 Compose loop callback contexts and return memory effects
2e867ce6cc Project callback effects without specializing synthetic frames
958a70310c Keep callback-local storage outside native stack facts
5e05f2732a Limit callback summaries to resolved nonrecursive calls

post-13aOPX: different B; one indexed load, refused B12839 / P0xdc9, processed 2368975, physical and rounded frame 480+0 B. Index add exit 0.
post-1O5BCt: generated in 306.6 seconds; bsame different; claim retained the indexed refusal of post-13aOPX; zero additional loads.
Tetragon 0/14 -> 0/14; representatives 0/2 -> 0/2. Other applications unchanged.

Local initialization evidence explores 585 states and reaches (position-base,count)=(4096,4096) or (4086,4086) after P0x62b. Conditional publication CFGs have no exit before the four inline or three callback publications when the count guards are untaken. Each region has two helper effects to compose. Count-first publication changes the equality residual from 0 to amount; pointer publication restores 0. Equality without the count bound cannot exclude the native guard. These are local/conditional analysis results; they export no production State fact.

No running jobs remain. The worktree was saved and removed at 14:35 UTC within its TTL. Saved candidates: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit187-20261207T143537Z/. Compiler scratch was removed; raw logs and outputs remain.

Exact source next step: restore the candidate chain; implement the bounded cell equality with a pending publication witness, initialize both native paths, compose helper effects, propagate through callback returns and loop joins, invalidate on unaccounted overlapping writes, and use it only on the positive-count P0xccb path while retaining no-progress values and ADD flags. Compare newly generated still-refused representatives with this task's B; load each different eligible B once. Generate the other twelve only after a representative acceptance, then land on named gains.

Blocker: implementation work remains in State and transfer; no external blocker. Receipt: kprog/results/verify-tasks/xtetlimit187/README.md. Raw: /workspaces/kprog-raw/xtetlimit187/.

Receipt commit: ce3babaafe6520d4bdf8381dd9e0a4a5b811c9c2 Record affine initialization, publication obligations and restored-candidate verdict.
