# xtetlimit190: native initialization cell equality

xtetlimit190: initialization transfer implemented; representative generation is running.

Saved candidates restored on current master:
8d8789a6b6 Reapply saved cursor relation prerequisites.
59a980f84f Track bounded native cell equalities and split publication witnesses.
4e9d1909bd Exercise bounded relations through helper and callback memory effects.
New unlanded commits:
8df73c5e76 Track exact map-root cell copies across native initialization joins.
a25502f61d Forget exact native registers when instruction effects are unknown.
bbef818d8d Exercise complete invalidation for unknown native effects.

At P0x61f and P0x62b the ordinary and callback-summary states retain the initialization relation through temporary and register copies. After P0x62b (entry P0x62f), both have the exact private-cell equality pointer[-168] = base[-200] + zext32(count[-160]), with count 4086..4096 and native RSP=-280. The annotated roots are buffer_heap_map and process_call_heap. The fact disappears at the join P0x792: the initial edge P0x75a carries it, while the loop predecessor P0x78c does not. At P0x9d1, P0x2b3f and P0xccb the stable and pending sets remain empty. The four inline and three callback publications and the positive-count endpoint consumption are unfinished. No endpoint rewrite was added without its premise.

Checks: 64 cases across eight focused suites passed (17 domain cases on the final test commit). Native request hashes are recorded. The final generated-state dumps precede any candidate load. A generation started at 8df73c5e76 was stopped before a verdict to correct invalidation for instructions without effects; interrupted-generation.json records its processes. The final generation uses a25502f61d production source, also present at bbef818d8d.

Retained counts at this receipt: Tetragon 0/14 -> 0/14; representatives 0/2 -> 0/2. Representative generation/comparison verdicts are pending. Other applications retain their counts; the other twelve requests have not been generated or loaded. Retained refusal: B12839/P0xdc9, processed 2368975, cursor offset -7..4102 against the 4352-byte map value, at 5e05f2732a (the predecessor's executable B was identical).

Background pipeline PID 1712480: /workspaces/kprog-raw/xtetlimit190/generate-and-compare.sh. It generates the two representatives sequentially under the generation-only 6 GiB limit, compares to xtetlimit188 using bsame.py's printed word, and invokes the claim/first-load/add protocol only for different eligible B. Guest loads run outside that limit. Expected finish about 2026-12-07 15:45 UTC. Outputs: generation.exit, pipeline.exit, load-results-post-13aOPX.json, load-results-post-1O5BCt.json, post-*-comparison.txt, post-*-frames.json, verify-identity.json and any load-*/ checker logs in the raw directory.

Worktree: /var/tmp/kprog-worktrees/kprog-xtetlimit190, HEAD bbef818d8d, created 2026-12-07 15:22:07 UTC; TTL ends 18:22:07 UTC. Keep it while the named pipeline reads it.

Exact next step: read the pipeline outputs and commit the completed comparison/verdict receipt. If a representative gains, generate only the remaining twelve requests without retained acceptance and land with wt.sh land xtetlimit190 on named gains. Otherwise save/drop this worktree with wt.sh drop xtetlimit190 and remove /var/tmp/kprog-tmp/xtetlimit190 compiler products, keeping raw evidence. Continue from the saved candidates: implement count-publication dispatch and all seven pointer publications with bounded guard transfer, helper/callback memory effects and loop joins; require the equality at P0x792 and the positive-count predecessor of P0xccb before consuming it as base+4096-kept. Generate the still-refused representatives, compare, and load each different eligible B once.

Blocker: unfinished publication and endpoint transfer, with the loop join measured above. No external blocker. No production landing yet.
