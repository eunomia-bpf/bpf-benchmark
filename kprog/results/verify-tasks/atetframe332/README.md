# Exact native comparison-index iteration

atetframe332: measured the comparison-head induction; numeric-iterator candidate generation and first-verdict pipeline running.

Unlanded candidate commits:
37b05d66ce4e39533e468eebb62ddb7d8a895f1b Represent exact native byte comparison indices with a numeric iterator
bbb6b6adee98c2a110bca704bf681b60fd1d58ca Recover saved native comparison lowering chain

Baseline B at 2ed32b23be retains its refusal after 16,777,217 processed instructions, first endpoint B63529 / P0x1b64. Its prior diagnostic contains 1,015,097 captured instruction visits. No first load or diagnostic capture was repeated. Transfer server 1595328 was stopped after collection.

The three heaviest captured backward-jump targets are B63520 / P0x1b30 (22,070 visits), B63508 / P0x1b24 (220 visits), and B22636 (114 visits; native-PC mapping absent). Same-instruction post-states reveal R4=0..99 at B63520 and 220 R2 pointer-offset descriptions at B63508. Their annotations do not print varying stack slots. B22636 prints varying R0/R7/R9 and fp-184/fp-248/fp-424. Full observed values and record origins are in head-state-evidence.json. The original analyzer preferred a preceding record and omitted following same-instruction state records; existing raw data supplied these values without another capture. Printed post-states and branch outcomes do not establish complete entry-state liveness; unprinted locations remain unrecorded.

The candidate represents the exact native index domain 0..min(unsigned native length, source cap+2)-1 with a numeric iterator. It retains access order, early exits, architectural register updates and NZCV, and executes the final native equality comparison after exhaustion. Six focused tests pass, including compiled emitted-index sequences at unsigned 64-bit boundaries and native access/exit/counter/flag comparisons. The saved nine-commit chain was recovered onto master 7164e03345 in one task worktree; freeze-open rows include measured B/P evidence before the iterator commit.

Counts before -> current, named cohort accepted/total: BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0. Candidate verdict pending. Full-application counts belong to the coordinator census.

Background jobs as of 2026-12-07T13:54:27.247498+00:00: generation PID 1613758; completion pipeline PID 1614202. Generation has the 6 GiB limit; the Spark guest load uses 16 GiB outside it. Expected generation about 14:00Z, then relay execution, one first load and transfer in the following few minutes. Raw output: /workspaces/kprog-raw/atetframe332. Source worktree: /var/tmp/kprog-worktrees/kprog-atetframe332, created about 13:48Z; TTL deadline about 16:48Z. No application timing run. Verification-tool commit: 6f5979a76ee584e25d5208d04cb6db9d696d782e.

Exact next step: once finish-status.json exists, read generate.rc, candidate-bsame.txt, candidate-frame.json, claim.rc/claim.json, load-results.json, vlog.txt and instruction-evidence.json. The pipeline compares against the retained 2ed32b23be B in atetframe326/gen, decides bsame by its printed word, and only claims a different B with a rounded call chain <=512 B. Claim exit 1 reserves the first load; 0 retained and 3 busy stop without loading. The transfer address is read from hostname -I; transfer.json records the current address and port. Relay request atetframe332-1 is created after generation and a reserved claim; fresh results go under results/atetframe332-001. Collection durably adds the actual verdict to vindex. Never repeat a completed claim, first load or capture. Repair only a missing phase on error. On named acceptance, wt.sh land atetframe332 and commit completed evidence/counts. On refusal, record the new endpoint and processed count, wt.sh drop atetframe332, and commit the refusal receipt. If the rounded chain exceeds 512 B, preserve its frames unloaded and save/drop. Saved candidate hashes above remain available.

Blocker: generation and its dependent first-verdict pipeline are running; only dependent background phases remain. The session ends under COMMON.md's no-waiting rule.
