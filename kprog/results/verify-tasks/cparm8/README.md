# cparm8: arm64 Tracee stack-reload representative selection

Tracee post-rLjXt6 accepted/refused: 0/1 -> 0/1. B at candidate 0517ff5ce5223b4fe2109310c62d33d260542695 was generated, compared with cparm5 by bsame.py (different), claimed and loaded once on Spark1, and indexed as refused. The standard checker processed 16,777,217 instructions and stopped at B8183, mapped to P 0x1a40: ldr x14, [x13, #8]. Main frame 368 B; helper frame 48 B; rounded chain 448 B. The earlier B at 1ca291c356 retains its refusal at B8892.

The candidate restores cparm5 compact tags and bounded fill within the current single-helper layout, and defers architectural scalar reads until no typed representative is selected. Production delta: 23 added / 17 removed lines; freeze evidence: 2 added lines. The candidate did not gain and was saved, then the worktree was removed with wt.sh drop.

The actual binding macros compiled and ran with -O2 -Wall -Wextra -Werror. A matching typed binding avoided an unavailable scalar map; the unmatched fallback and all 32 dynamic indices returned their original values. git diff --check passed. The source and executable check log remain at /workspaces/kprog-raw/cparm8/binding-check.c and binding-check.log.

Generation and its logs, B and proof objects, request context, guest input and output archives, file-identity manifests, stock-checker log, compressed generated source, and the candidate patch remain under /workspaces/kprog-raw/cparm8/. Verdict insertion released the shared-index claim. The owned transfer server was stopped. There are no pending jobs or claims and no production landing.
