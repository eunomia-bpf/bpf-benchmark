# Direct arm64 read-tag dispatch

Candidate source commit: dd4edf079f8f5fe3dba91739d059ae3f9b015ba6, Dispatch arm64 read tags directly from the base tag. It restores candidate34.patch and replaces read-tag classification followed by a switch with direct predicates. Cumulative production change: three files, 71 insertions and 43 deletions. Relative to round34, this session changes only ARM64_SIM_L_MEM_READ_TAG_INTO in kprog/arm64/arm64_sim_local_bpf.h. Design sentence: a once-verified, faithful ISA interpreter is specialized to the target native code.

The before/after extracted tag macros passed 1,572,864 tag, routing and refusal comparisons. Python compilation and git diff --check passed. Generation completed successfully for post-BGQq50 and post-H1lcV9 only. Each generated B differed from the latest retained B according to bsame.py. The verdict index granted one first-load claim per B. Each received one stock-checker load on Spark1; the guest completed with status 0 and uploaded candidate35-result.tar.gz.

Results at candidate dd4edf079f8f5fe3dba91739d059ae3f9b015ba6:

- post-BGQq50: refused at B9304, processed 16,777,217 instructions, stack depth 416 B.
- post-H1lcV9: refused at B10445, processed 16,777,217 instructions, stack depth 224 B.

Both refusals are processing-limit outcomes. No source-semantic rejection was established. Retained named-cohort acceptance counts are unchanged: arm64/Tracee 13/31 -> 13/31; arm64/Tetragon 0/2 -> 0/2; x86/Tracee 7/8 -> 7/8; x86/Tetragon 0/2 -> 0/2; total 20/43 -> 20/43. No acceptance gain occurred; production was not landed.

Blocker: bws.sh repeatedly returns container not found (dev). Read-only cluster inspection reports the Workspace dev container not ready and FailedMount: its persistent volume has not been attached yet. No infrastructure changes were attempted. This prevents the required shared-tree receipt commit and wt.sh drop. The receipt commit is not complete; verdict-index add completion is unconfirmed.

Retained files:

- Workspace PVC: /workspaces/kprog-raw/copyhelper35/ contains generation artifacts, source35-commit.txt, compare35.py, package35.py, collect35.py, tag-check35.py, tag-before.h, tag-after.h, candidate35-comparisons.json, contexts35/, transfer35.log, collect35.log and the uploaded candidate35-result.tar.gz.
- Spark1: /home/yunwei37/kprog-verify/copyhelper35/ contains evidence35.json, candidate35-result.tar.gz, client35.log, spark-load35.py, spark-client35.py and the package/guest files. Both loads have finished. No additional loads are required for these B.
- This laptop task directory contains result.md, evidence35.json and candidate35-result.tar.gz as recovery copies.

Exact next step: when the existing Workspace becomes ready, read /workspaces/kprog-raw/copyhelper35/collect35.rc and candidate35-comparisons.json first. If indexing is incomplete, use collect35.py on the already-uploaded archive to add the two existing verdicts; never claim or load these B again. Verify the source commit is retained in the repository object database and inspect /var/tmp/kprog-worktrees/kprog-copyhelper35 before using wt.sh drop copyhelper35. Preserve its diff/commit if the worktree survived; the candidate source commit is the recovery point if its container-layer files did not survive. Copy this receipt, the comparison/index records, tag-check35.py, evidence35.json and instruction excerpts into kprog/results/verify-tasks/copyhelper/round35/ and commit them with coordinator/csub/commit.sh. Do not land the candidate without a gain.

Then map B9304 and B10445 to their generated-source/native labels from the retained objects with llvm-objdump-18 and the existing round34 map34.py method adapted to copyhelper35. Investigate the reachable tag/payload alternatives at those positions while preserving native bytes, pointer identity and recovered-fault observations. Start from kprog/arm64/arm64_sim_local_bpf.h, kprog/verifier_shaping.py and evidence35.json. Only requests still lacking retained acceptance enter the next generation step.

Generation PID 295098 completed. Spark client PID 1438393 completed both loads and upload. Workspace transfer PID 298047 and collector PID 298048 were started before connectivity failed; their termination/index completion cannot currently be queried. No generation or guest load is pending. Do not signal any reused PID.

Recovery 2026-12-04 round36: Workspace transport restored. Both retained refusals are present in the verdict index (lookup exit 0); zero reloads. The reaper saved candidate dd4edf079f at /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper35-20261204T223721Z and removed its worktree. Both load jobs and collection completed. The round35 receipt is committed by the continuation.
