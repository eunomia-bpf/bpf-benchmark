cptracee25: measured cause recorded; candidate generation and first-verdict pipeline running.
Unlanded commits: 3fbcb006f2 count-preserving lowering; 237ea9f58e bounded map-copy iteration; 27f8d408d8 finite remaining-copy iteration; 4ddb58e4cb mixed-width scalar spill preservation (101 production lines, one freeze row, 53 initial test lines); 579e48c3a1 scratch-liveness test correction; 690735d7f1 join/backedge tests.
Tracee post-3EJcuD before 0/1 accepted; retained after 0/1; candidate verdict pending. No application census.
Restored B same as retained dd10f34f31817667d90795539f1bb391d1807a5378b4217fdad52851ac95f1ca; zero reload.
Measured cause: B58271 tag6 stored low-word; B59938 reload becomes [0,2^32-1], masked to [0,255], leaving tag4 arm reachable; B59943 materializes the unbounded stack offset at native P0x25cc ADD RDX,344.
337 differential cases and 10 eligibility cases pass. Initial scratch fixture assertion was corrected in 579e48c3a1; no production change was required for that fixture.
PIDs: generation 307339, finishing pipeline 309235. Expected finish about 22:18 UTC. Outputs under /workspaces/kprog-raw/cptracee25/; terminal marker pipeline-candidate.end. Pipeline compares B, claims, loads a different reserved B once, and indexes its verdict. Guest outside 6GB generation limit.
Worktree /var/tmp/kprog-worktrees/kprog-cptracee25 remains for the running generation; created about 21:54 UTC, TTL 3h.
Exact next step: read pipeline-candidate.end, bsame-candidate.txt, claim-candidate.exit and load-candidate/x86_kvm_corpus_20261201_143829_608812-post-3EJcuD.json. If accepted, wt.sh land cptracee25 and commit the final receipt; otherwise map the first refusal, retain the indexed verdict and save/drop cptracee25. Do not reload same/retained B.
Blocker: candidate generation and first-verdict output pending. Raw and receipt paths: /workspaces/kprog-raw/cptracee25/ and kprog/results/verify-tasks/cptracee25/README.md.
