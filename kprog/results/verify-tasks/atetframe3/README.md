# arm64 Tetragon helper release storage

Tetragon named cohort: 0/16 accepted before and 0/16 after. programs.tsv preserves the sixteen prior refused observations with their original B and commits. This session generated two representatives in each of two candidate revisions and performed zero loads and zero claims. The other fourteen were neither generated nor loaded. Application-wide counts remain the coordinator census's responsibility.

Saved production candidates:
- b5cb7348cb: end released pointer carrier lifetimes after helpers; cumulative +54/-2 in two files.
- efcecae97e: move the lifetime end within helper expansion; incremental +17/-10 in two files; cumulative +61/-2 in three files.
Both are saved unlanded at /workspaces/kprog-raw/worktrees-saved/kprog-atetframe3-20261204T185430Z. This session's first candidate adds nine lines beyond 4046a32205; the final candidate adds sixteen lines in two files beyond that predecessor.

Offline frame measurements, post-JJoagQ / post-BZEDvA: predecessor 4046a32205 664/664 bytes; b5cb7348cb 672/680 bytes; efcecae97e 672/680 bytes. Each revised B differs from the predecessor according to bsame.py. Moving the clear within helper expansion produces the same B as the first candidate, for both requests. Four compiler outputs represent two distinct revised B objects; no checker observation is asserted for them.

Deepest revised spills: post-JJoagQ pre-slot 513 at -672, post-BZEDvA pre-slot 519 at -680, each four bytes. These receive scalar release conditions through pre-slots 482 and 489. For each deepest store, predecessor traversal reaches 232 definitions: 184 assign 1 and 48 assign 0. The consumed values select source-stack release operations at helper PCs 0x1444 / 0x1494. These helpers have no known-SP specialization in the generated C. release-conditions.json traces the SP value through source architectural SP updates, including -48, -16 and -32 byte adjustments; frame-evidence.json retains the B-slot and C/native-origin chain. These are auxiliary predicates for P's stack release, rather than bytes of an architectural stack object.

The transformation clears only standalone pointer carriers for complete represented words below a statically known source SP, after the release has set scalar tags. It preserves architectural bytes and active complete pointers. The resulting storage measurements are retained above.

Validation: Python syntax, diff checks, commit hooks, four successful generations, executable-object comparisons, frame extraction and reaching-definition tracing. P, the checker and verification launchers were unchanged. There were no timing runs. Generation used task-local gen.py at each candidate commit with empty source diffs.

Raw logs, objects, comparison outputs and full analysis: /workspaces/kprog-raw/atetframe3/. Compiler intermediates: /var/tmp/kprog-tmp/atetframe3/. All generation and analysis jobs finished.
