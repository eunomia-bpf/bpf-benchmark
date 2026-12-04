# arm64 Tracee exploration-limit continuation

Source base and verification-tool commit: 805b073e43623909dc6a0e172a5f271300ce9675. The inherited pair1 generation and tool source used fd603d08cd2b0fd8450b539b55cc1bb2fd4de7ea. Candidate patches and actual guest identities are in evidence.tar.gz. Native P and the checker are unchanged.

Tracee focus (post-DdXTqg, post-MK9IhI, post-tOqwks): 1/3 accepted before, 1/3 after. Final five-request set, including post-3Uazo3 and post-VOLYpk: 3/5 retained single-function acceptances before, 3/5 after; zero gains and zero losses for the final candidate. post-MK9IhI, post-DdXTqg and post-tOqwks reused their gen-base verdicts after bsame. Newly generated post-3Uazo3 and post-VOLYpk were each loaded once and accepted.

The two-tag-word candidate covered all 15 original requests and accepted 2/15. Its post-3Uazo3 B was accepted; its post-VOLYpk B was refused at B134 for a stack write at -536. That candidate remains saved. The earlier outlined post-DdXTqg acceptance remains recorded in the retained index; the objects tested here have one executable function.

The final NOP recognition candidate changed one production file by +13/-2 lines. Four padding layouts and three alternate-entry layouts passed the selection check. Actual post-tOqwks P0xbc0 selected scalar-copy shaping after the change, while the final B remained bsame with gen-base. post-DdXTqg also remained bsame. Their retained refusals are B5634 and B4650 respectively, each at 16777217 processed instructions. Base evidence places them near P0x298c and P0xb2c. The source-level selection change alone did not change these two B objects.

29 newly generated B objects were loaded once in this continuation. Three final candidate objects reused their retained verdicts, and merge1 reused three earlier objects. programs.tsv records each load and the final retained verdicts; vlog-summary.tsv preserves the one-line checker summaries. evidence.tar.gz keeps the logs, short register/branch contexts, source mappings, comparisons, patches, checks and input tables. Other named-request work, including the added aptr cohort, remains for continuation. No P-side cause is claimed.

No production change landed. The worktree was saved with wt.sh drop alimit5; raw data remain at /workspaces/kprog-raw/alimit6/.
