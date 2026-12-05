# Tracee arm64 counted-loop exit candidate

Completed 2026-12-05T06:47:25.102214+00:00.

The cohort is post-BYpc61, post-JKA8lH and post-xKDiTz. Tracee generation is 3/3 -> 3/3; acceptance is 0/3 -> 0/3. Each generated B at candidate 9fa55f87adec9dbfd0171699dbfc820be8376524 compares same to its most recent retained B using bsame.py. All three claims reused indexed refusals; there were zero new loads and zero pending claims.

The candidate replaces the final equality branch of already recognized zero-based single-step counting regions with iterator exhaustion, retaining native comparison flags. It includes the saved frontend duplication setting and scalar copy-function boundary. Production difference is +8/-3 lines, freeze-opening records +3, tests zero. It follows design.md's faithful interpreter specialization through compiler constant propagation. No production change landed.

The candidate's counting-region path matches zero regions in these requests. The comparison at native 0xcf4 has its unique entry at 0xce4 from 0xce0, while the existing planner assumes the header follows the equality branch, at 0xcfc. The entry/header check therefore keeps the original code. The byte-comparison loop also uses a two-position induction step, outside the planner's single-step condition. loop-shape.json records the checks at 0xc30, 0xcf4 and 0xe78 for each request.

Retained refusal evidence remains attached to the earlier B: post-BYpc61 and post-JKA8lH reach the processing limit at B5204 with stack 432+0; post-xKDiTz reaches it at B23507 with stack 448+0. Each processed 16777217 instructions against limit 16777216. The current executable B has the same indexed identity; its refusal was reused, not measured again. Other application counts remain with the coordinator census.

Generation used this task's worktree and gen.py, three workers on CPUs 8-19, each under 6 GiB. records.json records source and verification utility commits, comparisons, contexts and reused index results. Raw data, proof and B objects, source association, generation logs and scripts are in /workspaces/kprog-raw/agenerr4; evidence.tar.gz preserves the objects and generated source. The saved candidate is named in drop.log. Generation, index driver and both Spark workers completed; no guest load was launched.
