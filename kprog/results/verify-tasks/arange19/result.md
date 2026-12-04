# Arm64 byte-copy lowering continuation

Cohort counts: Tetragon 0/31 -> 0/31; Tracee 3/13 -> 3/13. The sole generated request was post-DtnFwf. post-BCcnzN, post-j1Jnx6 and post-DVhNxO kept their recorded acceptances with zero generation and zero load.

The predecessor Spark result for B at 0d64613054 was recovered and indexed: refused at B22325, with 16777217 processed instructions and stack depth 320. P0xdb0 is the byte store in the loop at P0xda4. An independent MOV x25,x28 between initialization and the loop prevented the existing copy representation from matching. Candidate 17641493d4 adds that form; 22afe98f60 checks W/X register aliases. The matcher checks independent initialization, counter overwrites, and incoming branches. B at 22afe98f60 was compared, claimed and loaded once: refused at B29370, with 16777217 processed instructions and stack depth 320. Its full inline chain maps to P0x2a14, generated line 29595, VerifierLoopShaping.h:64.

Candidate 134c1d7d10 replaces the scalar copy cursor remainder with its identity mask over all 4095 native iterator positions. The native limit comparison retains the original prefix. The latest observed verdict is refused. Each verdict remains with its own B and source commit; the verify-tool commit is 508fd438b146880fc4b7de0b44b8087745cb7257.

The existing scalar-copy differential receipt retains 98304 passing cases for bytes, extent, return and recovered-read choices. This session adds matcher boundary checks and the 4095-position cursor identity check. P, the stock checker and timing workloads have no changes. No P-side semantic refusal has been proved.

Raw records and B: /workspaces/kprog-raw/arange18/ (new candidates) and /workspaces/kprog-raw/arange14/ (recovered v20).


Closure: no production commit landed because post-DtnFwf remains refused. The four candidate commits are preserved under /workspaces/kprog-raw/worktrees-saved/kprog-arange18-20261204T095949Z. Production delta against 29f87edfb9: 13 inserted / 1 removed lines across two existing files; no production tests or configuration added. The persistent verdict index contains all three observations, including the recovered predecessor load; this session made two actual loads, one per distinct B.

Latest observation: B at 134c1d7d10 refused at B24715, with 16777217 processed instructions and stack depth 320. Its full inline chain maps to P0x1e44, `ldr x14,[x13,#8]`, generated line 21510, arm64_sim_local_bpf.h:1406. This is a processing-state limit; no P-side semantic refusal is proved.

Exact next step: create the next task worktree and continue post-DtnFwf from the saved candidate commits/patch after reading candidate-commits.txt, candidate.patch, mapping23.json, B24715-source.txt and records23.json here. Inspect the incoming state and full loop context of P0x1e44 from /var/tmp/kprog-tmp/arange18/sources23/ and the B at /workspaces/kprog-raw/arange18/gen23/. Decide whether to retain the independent-MOV matcher and fixed cursor candidate in the next cumulative change, then generate only post-DtnFwf, compare with the retained v23 B, claim and load each different B once. The other 40 cohort requests retain predecessor records; post-BCcnzN, post-j1Jnx6 and post-DVhNxO retain their acceptances.

Generation and loads finished. No background generation/load PID, pending claim, or expected finish time remains. The Spark guest was sent its task finish signal. No timing run occurred.
