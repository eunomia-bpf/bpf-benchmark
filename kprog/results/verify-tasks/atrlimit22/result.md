# atrlimit22 result

Closed the named restore-tag-join diagnosis as P-side for post-BYpc61 and
post-JKA8lH, using each retained atrlimit21 log and proof object. No production
change, generation, load, timing run, worktree, compiler or guest.
Tracee pair 0/2 -> 0/2; accepted control 1/1 -> 1/1;
five-request group 1/5 -> 1/5. Other applications untested.

P0x322c..0x3234 is a common exit, so B122413 -> B71089 is a layout edge.
The concrete packed restore tag becomes scalar and its temporary is cleared
at B122410. The actual native byte-copy loop is P0x5018..0x5034.
Each retained log tail shows indices 0..531 at B121905, 531 full states with
identical packed tag words, and varying native scalar length/source bounds.
Both refusals remain B121876, 16777217 processed instructions, stack 448.
The diagnosis describes this observed path, not all possible compiler work.

Next: close this pair's tag-join task; select another unresolved request.
Start from kprog/results/verify-tasks/atrlimit22/README.md and
loop-state-summary.json; raw evidence /workspaces/kprog-raw/atrlimit22/;
original logs and proof objects /workspaces/kprog-raw/atrlimit21/.
Verification driver c6db3ef927932077af2c9cbe7b9507c483d222f9.
Blocker to acceptance: stock-checker exploration limit with frozen P.
