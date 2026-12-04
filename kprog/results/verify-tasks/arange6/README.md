# Arm64 private-string range facts

Production fd0ad57218: 2 added lines and 1 replaced line in kprog/verifier_shaping.py, landed with wt.sh land arange3. Pass 2 retains private-stack terminating-zero facts across memset/memcpy whose destination is proven outside private stack storage. Private, unknown and ghost destinations still erase facts.

| Named application cohort | Before accepted | After accepted | Requests |
|---|---:|---:|---:|
| Tetragon | 0 | 0 | 31 |
| Tracee | 0 | 2 | 13 |
| Total | 0 | 2 | 44 |

These are the aframe31 handoff requests. Full-application counts come from the coordinator census. The other 42 retain their refusal records; their P-side/B-side classification remains open.

post-BCcnzN: accepted, 247277 processed instructions, stack 296. Its previous refusal read offset 296+56 in a 352-byte frame. Native P load 0xfd8 reads a private string whose terminating-zero fact was erased at a disjoint memset.

post-j1Jnx6: accepted, 8589747 processed instructions, stack 344. Its previous refusal read offset 304+64 in a 368-byte frame. Native P load 0x2424 has the same fact-loss class. The preserved zero within the first 112 bytes bounds each original byte-copy loop.

Both requests pass negative mutations for unknown, private and ghost destinations and unknown helpers. Both memset and memcpy preserve the fact with a proven external destination. Fact analysis over all 44 retained P objects changes exactly these two requests (fact-impact.json); none of the entry verdicts was accepted.

The final post-BCcnzN B differs and was claimed and loaded once. The final post-j1Jnx6 B is canonical-same as the earlier accepted candidate and reused its verdict. comparisons.json records comparisons, contexts and logs. The earlier larger candidate and its acceptances remain in /workspaces/kprog-raw/arange3/zero6/; the production change is reduced to the helper fact-preservation condition.

Generation base f22ece2fcfc53a4ae35917dde4265af04c3a8f01 plus minimal6/source.patch. Verification tools commit 508fd438b146880fc4b7de0b44b8087745cb7257. Raw generation, contexts, claims, logs, source snapshots and checks: /workspaces/kprog-raw/arange3/minimal6/. The stock arm64 guest ran on spark1 KVM. Both generation jobs and guest drivers finished with exit 0.

Prior unlanded experiments remain in /workspaces/kprog-raw/arange3/pre-arange6.patch and numbered raw directories. Their changes were excluded from the production commit. The arange3 worktree was removed on landing.

The next word-width candidate is generating in a separate arange6 worktree; PID, expected finish, retained patch and first-load procedure are in result.md. Its pending results are excluded from the counts above.
