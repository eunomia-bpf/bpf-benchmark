Sparse Boolean publication lowering

xtetlimit139: sparse Boolean lane candidate committed; generation and first-verdict pipeline running.

Production candidate: fd091a4b95 Keep packed Boolean lanes at proved native offsets (not landed; 9 production/evidence paths, 2,301 insertions and 54 deletions versus base 3e4d3e5dd3).
Predecessor candidate 43db813b16 completed: post-13aOPX refused at B21951, processed 16,777,217, frame 496 B, 55,203 instruction slots; post-1O5BCt reused the retained refusal for identical B. No repeated load occurred in this session.

Measured target: retained 48fdbf2649 capture attributes 1,981,236 visits to P0x1d00..P0x1d3f, including 852,960 at P0x1d30. Current 43db813b16 B21574 shifts the proved offset {0,4,8,12} right by two before selecting a bit. It is the only matching publication shift in that B. Intended reduction: one instruction per publication, 85,296 visits in the retained capture.
Change: retain Boolean bits at native positions {0,4,8,12}; seed/mask/all-lanes predicate become 4369; final native stack reconstruction extracts bits 0,4,8,12. All native loop iterations and scalar/map-value recovery remain present. Follows design.md's faithful ISA interpreter without inserted checks.
Checks: 32,768 exhaustive update-prefix comparisons across both seeds verify every lane and partial-prefix AND/OR result; 14 CFG guards, 500 CFG model cases, and 2,048 representation comparisons passed.

Counts before -> after (retained landed acceptances): Tetragon 0/14 -> 0/14; representatives 0/2 -> 0/2 pending candidate verdicts. BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0 within this task. The other twelve requests were not generated.

Background PID 747633: /workspaces/kprog-raw/xtetlimit139/complete.sh, started 2026-12-07T00:31Z, expected completion about 00:36Z. Pipeline generates both representatives with a generation-only 6 GiB limit, checks frames <=512 B, compares each with retained 43db813b16 B using bsame.py, then uses lookup/claim/add and loads only changed reserved B once. Guest loads run outside the generation limit. Claim retained/busy results stop the load. Outputs: candidate-generation.exit, candidate-gen/*/gen.json, candidate-frames.json, post-*-comparison.txt, post-*-claim.json, candidate-load-results-post-*.json, post-*-vlog.txt, completed.utc.

Active worktree: /var/tmp/kprog-worktrees/kprog-xtetlimit139 at fd091a4b95, created about 00:27Z; remove or land before 03:12Z to stay inside TTL. Prior xtetlimit138 worktree was saved/dropped at /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit138-20261207T003111Z. Logs and retained B remain on /workspaces. Compiler scratch remains while generation uses it.

Exact next step: read completed.utc, candidate-generation.exit and both per-request candidate-load-results JSON files; summarize actual load logs with coordinator/tools/vlog.py without another claim/load. Check source identity, frame/instruction counts and bsame results. On named acceptance, generate the other twelve unaccepted requests with the same source, compare and claim/load only changed B, refresh freeze evidence and land with wt.sh land xtetlimit139. On refusal, retain the new verdict beside 43db813b16, save/drop xtetlimit139, delete only its compiler scratch and commit the final-verdict receipt. Inspect a failed process only to finish its missing step. Read verify-identity.json for exact launcher/guest-checker provenance.
Blocker: prior B reaches the processing limit; new candidate verdicts are in progress. No external blocker. Session ends because only the running pipeline remains.
