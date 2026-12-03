Receipt checkpoint for xcensus10; production sources unchanged.
Generation source 10bc606d7d8e499568df55f2004dc3906a2ffda0; verification utility c6db3ef927932077af2c9cbe7b9507c483d222f9.

0600Z accepted/loaded -> refreshed accepted/loaded (pending):
bcc: 20/25 -> 24/25 (0 pending, 0 generation errors).
cilium: 33/64 -> 57/64 (0 pending, 0 generation errors).
katran: 1/1 -> 1/1 (0 pending, 0 generation errors).
otel: 6/14 -> 8/10 (4 pending, 0 generation errors).
tetragon: 19/116 -> 0/0 (117 pending, 0 generation errors).
tracee: 17/167 -> 0/0 (167 pending, 0 generation errors).
Total: 96/387 -> 90/100 (288 pending, 0 generation errors).

BCC post-12BpXc and post-hrK7nx: introduced by 5703027559f9294c387e51a8d321792429d81815; repaired by 9f8266388d7db0ea95c1b0c9b70ae99e2932c2a3. Both are accepted here, 6,822 processed instructions each. BCC is 24/25 with no previous acceptance lost.
post-JnVyYp: retained packed-MIR llc-18 emission error exceeds the configured 4096-byte BPF stack limit; fresh generation remains pending.

Exact next step: continue generation group 1676798 and loader group 1676799. Run python3 /workspaces/kprog-raw/xcensus10/status.py < /dev/null and inspect generation.log, loads.log, generation.rc and loads.complete in that raw directory. Their worktree /var/tmp/kprog-worktrees/kprog-xcensus10 was created 08:48Z and reaches its three-hour TTL at 11:48Z. Preserve the worktree while generation uses it.
After the batch completes, run python3 /workspaces/kprog-raw/xcensus10/prepare-receipt.py < /dev/null. Start from receipt/counts.tsv, transitions.tsv, verdicts.tsv, generation.jsonl and groups.md. Commit a fresh complete receipt with csub/commit.sh; then wt.sh drop xcensus10. Isolate only new accepted-to-refused requests. Preserve each source-specific outcome.
The old groups 1621668 and 1561812 ended. xcensus8-attempts.tsv records 120 attempts, 118 verdicts and two interrupted attempts without verdicts. Old outputs and unfinished logs are retained; the old worktree was saved and removed.
Blockers: no access failure. The all-program refresh is ongoing.
