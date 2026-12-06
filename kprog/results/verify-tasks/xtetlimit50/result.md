Commits:
0d5f46f04a Canonicalize source-proven scalar frame words before partial stores (saved candidate; 58 production lines plus 3 freeze-evidence lines; 3 replaced).
Ten restored prerequisites are listed in candidate-commits.txt; no production change landed.
Receipt: Record scalar frame-word state evidence and candidate refusal (hash supplied in the final response).
Tetragon named cohort: accepted 0/14 -> 0/14; refused 14/14 -> 14/14.
Ten source-fact boundary checks and 3,200 byte-preservation/lifetime cases passed.
One diagnostic capture of B at dd703250fe: 687,030 visits, 3,597 distinct instructions, B34467/P230a, processed 16,777,217, frame 504 B.
At B34944/P234d, 1,389 visits split into cells 8/9 tags 9/9 (1,133), 0/0 (136), 0/9 (120). Reaching writes and exact source scalar-word facts are recorded.
Candidate 0d5f46f04a: generation exit 0; bsame different; instruction slots 67,129 -> 67,148; frame 504 B rounded 512 B.
One ordinary load: claim reserved; refused at B31921/P1d30 after 16,777,217 processed; add recorded the verdict.
Saved stack: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit50-20261206T015057Z.
Worktree and compiler scratch removed; full-state log compressed; no task jobs remain.
Next: restore the eleven-commit stack and take 0d5f46f04a B's first diagnostic capture. Trace B31921/P1d30's indexed 32-bit frame store (finite offsets 0,4,8,12), its representative tags and state domains, then specialize only source-proven operations within 512 B and compare/claim/load each different B once.
Blocker: processing-limit refusal remains; no infrastructure blocker.
