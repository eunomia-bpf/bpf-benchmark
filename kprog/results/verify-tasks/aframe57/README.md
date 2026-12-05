# post-TNNfTY retained candidate verdicts

Tracee named cohort: accepted 0/1 before, 0/1 after. No application-wide census was run. The request retains its refusal at every completed candidate. Batch 003 records a loader error; batch 004 records the completed stock-checker refusal for that same candidate. The existing archives and index entries were read without loading any B again.

The seven retained batches are listed in verdicts.tsv, with source commits, instruction sites and processing counts. Batch 007 at 8ecbca9c9a stopped at B49528 after 16,777,217 processed instructions, with stack depth 480+16 B. Its result was recovered from Spark1 and durably added to the shared verdict index under its existing aframe56 claim. Its B was not reloaded.

Verification source: 42fcceacadeccb063f960d8a1beeaca6b036c403. Raw objects, contexts, generation logs, checker archives and differential results remain under /workspaces/kprog-raw/aframe54/. The retained numeric-tail differential result reports 289,344 exact-byte and extent cases passed. Candidates 061f0e8778 through 8ecbca9c9a remain in the existing aframe54 task worktree; none has landed. This receipt changes no production code.
