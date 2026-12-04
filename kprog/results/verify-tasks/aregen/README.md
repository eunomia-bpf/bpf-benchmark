# Arm64 MIR local value names

Snapshot 2026-12-04T14:15:40.550810+00:00. Production candidate cab3b0c38fec7666242d24a734dd196fc426e71e remains in /var/tmp/kprog-worktrees/kprog-aregen.

Production change: kprog/verifier_shaping.py, four insertions and one deletion. The arm64 MIR reader preserves complete local value names using LLVM's unsigned maximum name size. A captured affected request has 202985 distinct IR value definitions. Two names have lengths 1030 and 1029 and share their first 1024 characters. LLVM's default parser truncation reports a duplicate definition. The same ordered MIR compiles with complete names. The compiler fixture records the corresponding original failure and successful parse. Source P, generated operations, the standard checker and performance paths have zero changes.

The old and new frontend pipelines produce identical frontend bitcode for post-7Jk1zZ (SHA-256 be45d9c3e89a8572ae8660591516b614f7737f58c52805db02c7b533dd7e6c20). This rules out 590469645a's pipeline delta for this request. Its generated C contains zero counted-region iterator markers. The remaining generator-source delta from b135caacbe parent to the captured source is kprog/verifier_range_shaping.h. history.py replays that exact auxiliary representative initializer delta in the compiler preprocessed input, with the original MIR reader settings. Historical replay status: generation-error. Culprit-associated retained acceptance post-HH7346 comparison status: waiting-for-culprit-isolation.

Named Tetragon requests: 8/8 generated, 0 accepted, 8 refused, 0 generation errors, 0 pending. Baseline at 06578a7a1207397185d43eee80da6017b4dc69fd has 8 generation errors. The older B refusals remain with their objects and commits. All changed named B are compared with bsame.py and pass through vindex claim/add. Equivalent B/context pairs reuse the existing verdict without another load. Counts cover these eight requests; the coordinator census owns application totals. Verification source: cab3b0c38fec7666242d24a734dd196fc426e71e; each guest archive records binary hashes, kernel identity and archive members.

Raw data, processes and scripts: /workspaces/kprog-raw/aregen/. The original arefresh jobs are left running. No performance run occurred. programs.tsv, counts.tsv, vlog.tsv and evidence.tar.gz preserve the snapshot.


## Generation regression closeout

Snapshot 2026-12-04T14:38:35.844931+00:00. Candidate cab3b0c38fec7666242d24a734dd196fc426e71e. Landed as ab347fe6ef5aeeb717bc5da74f5fcaffb51b10bb.

The arefresh generation-error cohort contains sixteen Tetragon requests at 06578a7a1207397185d43eee80da6017b4dc69fd. The earlier eight retain their generated objects and indexed refusals. This continuation generates only the remaining eight plus the task-specified Tracee request post-HH7346. Counts by application: tetragon {'refused': 16}; tracee {'accepted': 1}. programs.tsv records each object, comparison and verdict. Verification source: cab3b0c38fec7666242d24a734dd196fc426e71e.

The post-HH7346 comparison is `same af9c5f0b7dc3fd7bc3fc6a3b67345747f3fc58808cc73a55de7f96b3762eb809` and its status is accepted, using retained-index. The identical B keeps its accepted verdict without another load. Each other generated B is compared with its retained B and uses the shared claim/add protocol before a first load. New run logs, manifests, contexts and identities are retained in /workspaces/kprog-raw/aregen2/ and evidence-aregen2.tar.gz. Historical replay records in the earlier section remain as recorded; this closeout uses the coordinator's generation-regression landing criterion from the aregen2 task.
