# arm64 Tracee unbounded-access group

The seven named requests remain refused: accepted 0/7 before and 0/7 after.
Six requests have static frozen-P bounds defects. Newly generated B for
post-DdXTqg carries its original length bound and reaches the stock verifier's
65,537-jump complexity ceiling. No production change was landed.

| Request | Before | After | Recorded cause |
|---|---|---|---|
| post-5BycZy | refused | refused | P-side bounds defect |
| post-7Qnv2s | refused | refused | P-side bounds defect |
| post-Fa3tiZ | refused | refused | P-side bounds defect |
| post-NgKbN3 | refused | refused | P-side bounds defect |
| post-XNsb6b | refused | refused | P-side bounds defect |
| post-hy9rXv | refused | refused | P-side bounds defect |
| post-DdXTqg | refused | refused | B state-expansion complexity |

Each of the six P-side records names the retained native-object, metadata and
disassembly hashes. Its native access reaches beyond the recorded map value;
the common instruction window and each request's evidence are in records.json.
The original P and the standard checker stay unchanged.

The three new post-DdXTqg loads used candidates 8, 9 and 11. Each candidate
was generated from base da15e797e861f086984514c587125f904ca66017 plus its
recorded patch. Their full logs, B hashes, kernel identities, and generation
diffs are retained. Verification used kprog/verify commit
90eb95b995f2dd20e4f33995d7b83b62bc32ca9f; executable and script hashes are
in records.json. Candidate 10 generation was stopped before any load after
an edit assertion failed; its log remains in raw storage.

Raw output: /workspaces/kprog-raw/atrunbounded/.
The final candidate and all earlier patches are retained there. The worktree
was dropped with wt.sh because none of the named programs gained acceptance.
The application and all-program follow-up loads were not started.

Next: address post-DdXTqg's B state expansion on current master. Keep the six
frozen-P bounds defects recorded as refused. These are targeted task counts;
the coordinator's master census supplies application totals.
