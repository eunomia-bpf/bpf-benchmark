Tracee post-xKDiTz: retained candidate refusal and diagnostic handoff

Candidate 4c801024f73d13bba858cb15d35c0c9f1cc07d65 remains refused. First refusal B39424 / P0x37b4 (native LSR), processed 16,777,217 instructions; rounded call chain 448 B. Previous 195408164f: B51637 / P0x48d8, processed 16,777,217. The preceding comparison reported different executable program sections. The ordinary load was not repeated. Generation and verification source are both 4c801024f7. Its indexed verdict remains recorded in the agenerr188 receipt.

Counts before -> after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. Other applications keep their recorded counts; none generated or loaded.

One permitted diagnostic is queued on spark1 by spark-relay/req/agenerr189-1.sh. It captures the retained candidate from /home/yunwei37/kprog-verify/agenerr188/ws. Workspace server PID 1948205; diagnostic collector PID 1948208. Spark diagnostic PID 2294405; relay dispatch exited 0 (spark-relay/res/agenerr189-1.out). Expected finish is within about 10 minutes after relay dispatch. No production change or task worktree was created before the measured cause is available. Predecessor server 1934870 has exited.

NEXT: Read /workspaces/kprog-raw/agenerr189/diagnostic.done (or diagnostic.error) and loop-head-evidence.json once available. The collector writes histogram.json, loop-head-evidence.json and head-comparison.json, then stops the transfer server. Compare fp-352 and fp-64 forms at the heaviest head against agenerr187/loop-head-evidence.json; map those spill values to native registers in the 4c801024f7 B. Create the next task worktree through wt.sh; restore the candidate from 4c801024f7 and change the next measured value while preserving native semantics and flags. Generate only post-xKDiTz, record frames <=512 B, compare executable B using bsame.py, claim before a changed B's first load, then land on acceptance or retain its refusal. Do not repeat the ordinary load or diagnostic capture of 4c801024f7.

Expected outputs: /workspaces/kprog-raw/agenerr189/agenerr189-diagnostic-result.tar.gz, diagnostic/full-state.log.gz, diagnostic/identity.json, histogram.json, loop-head-evidence.json, head-comparison.json, diagnostic.done. Raw scripts and logs remain under /workspaces/kprog-raw/agenerr189.
Blocker: diagnostic capture and analysis pending; named request remains without acceptance.

Receipt commit: 7602e0411f3a3b1daed890eb5a54066f16af043f — record remaining-capacity candidate refusal and diagnostic handoff.
