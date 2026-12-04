# Five Tracee context programs: landed

Tracee named requests: B at 0a8a2de82dd8a611dbafece6fdddde0a53c17592 has 0 accepted / 5 refused. B generated at a2caf4f0d38908d9d61057e73338a07405157834 has 5 accepted / 0 refused. The five requests are post-4ZLWnI, post-Hj0Glo, post-KQGAIV, post-YJ8DaN and post-t7hfL4. These are counts for the named set; the coordinator census supplies application totals.

The changes landed and were pushed at e665bde858db59fd502d6b44641bfb5b165692cd. All three changed source files have the same SHA-256 after landing as the candidate used for generation. The four landed production commits are in landed-commits.txt. Their combined production diff is 80 inserted / 9 removed lines in three files; no production test or configuration files changed.

The entry-context alias changes were integrated with the current stack-cell tracking, including the helper-effect State cell_tags field. The existing standard numeric iteration is restricted to target-bytecode compilation; native C retains its original copy path. This follows design.md step 2: specialize the faithful interpreter to P and submit B to the stock static checker.

Five newly generated B were each compared with their accepted xctxtr4 round3 B. All five comparisons report same, so five prior acceptances were retained. Five read-only verdict-index lookups return accepted. This task performed zero loads and created zero claims. programs.tsv names candidate B, retained B, contexts, logs and source commits; verification-identity.json names the current verification-tool source and binary/kernel identities. The retained stock-checker verdicts used candidate source 51e11ad5acc04c419f38dc52ae55046b121356b1 and its verification-tool identity remains in xctxtr4/round3-verification-identity.json.

For each request the original refusal is B193735, u32 load through a context pointer displaced by 80 bytes, corresponding to P0x2d0b. The equivalent accepted B reads [80,84) at B207613 for P0x2d0b, and [80,88) at B225227 for P0x3008. context-read-evidence.json preserves the retained instruction mapping; executable-B equality and the matching native object SHA-256 carry it to this generation.

Checks: Python compilation passed for the three edited modules; the copy transformation passed 4097 byte-position differential cases; native C compilation passed with numeric iteration excluded; entry-pointer spill/disjoint-write, partial-stack-write and partial-register-write cases passed; the complete production diff passed whitespace checking. The initial native-only differential harness returned status 1 because its emitted fragment omits the normal native fallback instructions; native guard verification uses compilation, and byte-operation differential verification uses the target iterator fragment. Raw harness output remains under /workspaces/kprog-raw/xctxtr5/copy-native.log.

Raw evidence: /workspaces/kprog-raw/xctxtr5/. The task worktree was removed by wt.sh after landing. Generation and observation finished. No generation/load processes, pending claims, or expected finish times remain. No timing run occurred.

Exact next step: the coordinator continues its census on landed master using kprog/results/verify-tasks/xctxtr5/programs.tsv and summary.json. No further xctxtr5 implementation step remains. Blockers: none.
