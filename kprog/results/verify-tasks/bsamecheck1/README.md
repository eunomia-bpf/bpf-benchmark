# Printed-result comparison audit, 2026-12-07

The snapshot covers 53 distinct object pairs mentioned by the day's retained comparison artifacts and task receipts. Replaying bsame.py gives 34 `same` pairs, six `different` pairs and 13 pairs with a missing object. The six differing pairs resolve to four retained refused keys. All six claim calls returned retained (exit 0); zero keys were reserved and zero guest loads ran. Generation, source changes, production commits and worktree creation: zero.

[pairs.tsv](pairs.tsv) lists each pair's exact old/new paths, request, receipt aliases, printed output and disposition. [audit.json](audit.json) adds object hashes, available generation commits, retained lookup/claim identities and log summaries. The shared verdict index was checked for each differing pair before any load. Each `same` B retains its earlier verdict. A missing object stays recorded without regeneration.

The explicitly named decisions are covered: xtetlimit173 and xtetlimit174's predecessor decision at 7852233ad2 against xtetlimit171 (pairs 19/20); atetframe293's completed a581e33b4b candidate against 56c2a54082 (pair 4); atetframe295's completed 74573029bc candidate against 56c2a54082 (pair 8, and its direct predecessor comparison in pair 5); atetframe309's 72d95f1365 candidate against 51466d1844 (pair 6). They all print `same` now and receive zero loads. xtetlimit174's own subsequently changed candidate already has its own earlier verdict and is distinct from its recorded predecessor decision.

The current differing pairs have these retained verdicts:

| Pair | Current candidate | Retained task | Verdict | First index from vlog.py | Processed |
| --- | --- | --- | --- | --- | --- |
| 2 | 50d248947f | atetframe257 | refused | B18619 | absent in retained log |
| 21/22 | f6687ceabd | xtetlimit177 | refused | B17563 | 1,805,502 |
| 45 | 30582e4bc4 | xframe161 | refused | B329015 | 16,777,217 |
| 53/54 | 8f4c0461a7 | xtetlimit147 | refused | B12296 | 8,034,479 |

Pair 21/22 is the changed B whose first load was already completed and indexed by xtetlimit177 after its predecessor interpreted exit zero as equality. Pairs 2 and 53/54 compare current objects at paths previously used by an earlier `same` candidate; generation metadata and their already indexed first loads identify the later candidates. Pair 45 includes xframe160's baseline-equivalence diagnostic alongside the later object at that path; xframe161 already indexed the changed candidate. The current comparisons do not replace the earlier recorded decisions. For pair 2, vlog.py identifies B18619 in the retained shortened log, which contains neither a processed total nor a complete final refusal summary; its indexed status remains refused.

Discovery inspected the day's committed Markdown receipt paths, raw top-level structured decisions and bounded nested round/next/load comparison artifacts, plus dated TSV records. Search inventories remain under /workspaces/kprog-raw/bsamecheck1/: committed-receipt-same.json, structured-same.json, same-artifacts.json, nested-same-artifacts.json and tsv-same.json. Receipt continuations that discuss the same generated object pair are aliases, not additional loads. The inventory includes nine copied older census pair records and four current-check pairs whose earlier objects are missing, explicitly identified as such in audit.json. Validation-only text-IR fixtures such as agenerr145/text-ir-check.json compare unit-input objects and make no per-program load decision. Source-language uses of “same”, future driver instructions and arithmetic-equivalence tests make no completed load decision.

Counts in [counts.tsv](counts.tsv) describe the 23 distinct request ids appearing in this audit, including copied census records: Tetragon 0/10 -> 0/10; Tracee 7/13 -> 7/13; BCC, Cilium, Katran and OTel each 0/0 -> 0/0. These are audited-record counts, not an application census refresh. An acceptance is retained wherever the shared index records it, including earlier source commits. No earlier verdict changes.

This comparison step is complete. Every present differing B already has an indexed refusal, and every missing-object pair has its explicit disposition. The coordinator can continue the compiler work from the retained measured causes (xtetlimit177's P0xccb count/cursor interval and xframe161's processing limit) without another load of these B. If historical equivalence of the 13 missing-object pairs is needed, recover the named old objects from retained archives and rerun only their comparisons. No background jobs remain. Missing historical objects block those 13 comparisons; no first load remains outstanding.
