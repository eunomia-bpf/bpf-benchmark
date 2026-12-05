# Fixed-bound arm64 byte-copy iteration

Tracee named requests: post-BYpc61, post-JKA8lH, post-xKDiTz.
Retained counts before: 0 accepted, 3 refused. After: 0 accepted, 3 refused. Fresh candidate verdicts are pending. Full application totals remain with the coordinator census.

Candidate commit 3a8c8b6216fae4a9c469020ab1bcc888c39da371: four production files, 51 additions, 11 deletions. It is committed in the task worktree and is not landed. Start master e4c44a570e; verification-tool commit c65d03ba6587a59916d4e33853e8757c12664b10.

The fixed-bound recognizer admits a stack-address add between counter initialization and comparison. Numeric iteration retains the original byte loads, stores, counter updates, first-zero exit and flags. The saved scalar-read chain is restored within the one-helper layout. This follows design.md: specialize the faithful interpreter to P and compile B for the stock checker.

Whitespace and Python syntax checks passed. The reference-model comparison passed 4,165 cases across bounds 1, 2, 63 and 4095, checking copied prefixes, counters, byte results and exit flags. This is a model comparison, separate from generated-B execution. Newly generated post-BYpc61 source contains numeric iteration at P 0x2d4c and the original byte load and store. Compilation and new checker verdicts remain pending.

Raw files are under /workspaces/kprog-raw/agenerr22/. candidate.patch preserves the committed change. The prepared driver.py, server.py and load.py have passed syntax checks and have not run. No claims or loads started.
