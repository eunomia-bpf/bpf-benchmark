# cparm8: arm64 Tracee stack-reload representative selection

Request post-rLjXt6: accepted/refused 0/1 -> 0/1. Generation is running; there is no new checker verdict or load claim. The retained B at 1ca291c356 remains refused with 16,777,217 processed at B8892.

Candidate 0517ff5ce5223b4fe2109310c62d33d260542695 restores cparm5 compact tags and bounded fill within the current single-helper layout, and defers architectural scalar reads until a typed representative is unavailable. Production delta: 23 added / 17 removed lines; freeze evidence: 2 added lines. The task worktree retains the candidate; it has not landed.

A host compilation using the actual binding macros passed with -O2 -Wall -Wextra -Werror. It checked a matching typed binding with an unavailable map, the unmatched fallback, and all 32 dynamic indices. Source and log: /workspaces/kprog-raw/cparm8/binding-check.c and binding-check.log. git diff --check passed.

The measured cause and exact continuation are recorded in measured-cause.json and result.md. Raw generation output is on the PVC from the start. There are no timing runs.
