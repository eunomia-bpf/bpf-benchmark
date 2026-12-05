Step complete: collected the atetframe55-001 returned archive once, validated identities and indexed both first-load refusals; no repeat claim or load.
Unlanded source commits:
cd81132042 — Preserve release predicate dependencies during arm64 frame lowering.
5f54041170 — Retain code and outer-return tag spill dependencies.
b21ef9a539 — Preserve predicates selecting saved-return tag fallbacks.
Verification code: c65d03ba6587a59916d4e33853e8757c12664b10; external-stage script hashes are in provenance.json.
Tetragon retained counts: representatives 0/2 -> 0/2; frame cohort 0/16 -> 0/16. Other applications unchanged.
post-JJoagQ: refused, processed 254300, first refusal B224213/P0x1420, 8-byte stack write at -568.
post-BZEDvA: refused, processed 80732, first refusal B2345, inserted spill with BTF line 0 between P0x1c4 and P0x47c, 8-byte stack write at -520.
Both physical frames are 584 B (rounded 608 B); deepest accesses map to P0x1358 and P0x3044.
The source candidates were saved and atetframe55 dropped via wt.sh. Saved path: /workspaces/kprog-raw/worktrees-saved/kprog-atetframe55-20261205T231916Z.
Transfer server PID 82212 stopped after checking its command line. No background job remains.
Exact next step: restore the saved candidates in one new task worktree; reduce the remaining 584-byte frame storage at the measured spills while preserving return-tag, release and fallback-selection dependencies; integrate the external stages into generation, compare against these retained B objects and load only a changed unindexed object once. The other fourteen follow only after a representative gain.
Blocker to landing: neither representative gained acceptance; no production change landed.
Receipt: kprog/results/verify-tasks/atetframe57/README.md, verdicts.json, provenance.json, counts.tsv and evidence.tar.gz. Receipt commit is reported in the final response.
