# Tracee traversal state reduction

Named cohort: post-BYpc61, post-JKA8lH, post-xKDiTz. Before: Tracee accepted 0/3, refused 3/3. Application totals remain with the coordinator census.

Round two at d70b74d0c5 has three retained refusals: B262/B262/B277 after 236/236/247 processed instructions, stack 296+0/296+0/320+0. The global helper must return a scalar. All three verdicts are already indexed; this session performed zero loads for round two. Exact objects, contexts and logs are in round2.json.

The next candidate starts from the scalar-returning agenerr17 helper and addresses traversal state within main.

Candidate 2e91a00da0 preserves the global helper signature and loaded scalar return, normalizes the full caller output inside that helper, and lets main consume only the output. Relative to preparation 174905664a the production delta is +4/-3; the session delta is +2/-1. Hook and whitespace checks passed. This follows design.md step 2, faithful interpreter specialization checked by the stock checker. Generation uses that worktree, three processes, each limited to 6 GB; guest loads run outside that limit. The pipeline compares against retained B with bsame.py, claims the shared index, loads only new B once on the Sparks, records each verdict, and stops its transfer server after collection.

Retained B at 347f21df97 has three processing-limit refusals after 16,777,217 instructions. The first two have 1,576,501 total states, 22,959 peak states, 127 maximum states per instruction, and 400+0 stack bytes; the third has 1,531,921 total states, 24,373 peak states, 190 maximum states per instruction, and 392+0 stack bytes. The traversal source mapping, instruction tails and exact logs are retained in traversal-evidence.json.
