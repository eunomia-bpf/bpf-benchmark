# aframe21: combined arm64 auxiliary-layout candidate

Candidate 8d2d412d441dd4e7428010bd3f64236e3f7548a7 combines the two
saved aframe20 changes on master containing MIR compaction 2261e4706e.
The production delta is +22/-5 lines in arm64_abi.py. It preserves immediate
ADDS/SUBS stack aliases and joins copied-pointer provenance over finite
source words, following the design's faithful target-ISA specialization.
The candidate is committed in the task worktree and has not landed.

## Retained verifier counts

| Application | Before accepted | After accepted |
| --- | --- | --- |
| Tetragon named cohort | 0/33 | 0/33 |
| Tracee cohort with retained accepted control | 1/16 | 1/16 |
| Six named Tetragon requests | 0/6 | 0/6 |

There are zero completed new generations and zero new loads at this checkpoint.
The 48 pending request rows are 33 Tetragon and 15 Tracee; accepted-control.tsv
holds the separate retained post-NseALb row. Application-wide results remain
the coordinator census's responsibility.
Verification-tool commit: c6db3ef927932077af2c9cbe7b9507c483d222f9.

baseline-vlog.txt records one vlog.py summary per retained cohort log.
post-3JT6pR and post-7d0EC6 refuse at B0, fp-592 size=8, processed=1.
The retained short context for post-3JT6pR starts R1=ctx(), R10=fp0;
B0 immediately writes R1 to fp-592. No P-side defect is established.

## Completed preparation and layout diagnosis

Five copied-provenance cases and eight inherited arithmetic cases pass;
copy-checks.json and alias-checks.json retain their outputs.
The current generated post-3JT6pR proof has SHA-256
6b6e454e6b1056e92bc27316e9cc35bffa9731f9f682878916143b2d90b7a071.
Its layout has 35 auxiliary cells, 51 read entries, no unknown reads,
and native stack extent -496..0. This reproduces aframe20's layout
reduction from 62 cells. These are layout counts; compiled B frame size
and verifier acceptance remain pending.

The prompt-authorized inherited aframe13, aframe14 and aframe18 generation
processes were stopped by exact PID. stopped-inherited.json records all
20 affected processes. Their logs remain on the PVC.
The active pilot uses only the new task source. The source includes the
landed MIR compactor. candidate.patch is retained in the raw task directory.

## Exact next step

Keep the active generation and existing worktree:
- /var/tmp/kprog-worktrees/kprog-aframe21
- /workspaces/kprog-raw/aframe21/generation.log
- /workspaces/kprog-raw/aframe21/gen/*/gen.json
- /workspaces/kprog-raw/aframe21/checkpoint.json and process-checkpoint.txt

Pilot post-3JT6pR is in the clang frontend, before MIR compaction.
The driver is PID 1789792, gen.py PID 1789794, compiler PID 1789891.
Do not start a duplicate generation. The existing worktree has a three-hour TTL.

When gen.json reports generated, run pack-ready.py from the raw task directory.
It compares B with the latest available retained loaded B using bsame.py,
records comparisons.json, and omits identical B from the load package.
Transfer batch-001.tar.gz and spark-driver.py through the laptop Windows
OpenSSH/scp clients to /home/yunwei37/kprog-verify/aframe21 on spark1.
Place the archive in queue/, start spark-driver.py detached, fetch the
result archive and run vlog.py before reading refusal context.
The driver is prepared but has not been started; this session started no guest.

Continue generation from named-six.tsv, requests.tsv and accepted-control.tsv
with this existing worktree's gen.py and the existing gen output directory.
all-with-control.tsv combines the 49 rows; completed gen.json records are
reused by gen.py. Existing pilot B must not be regenerated.
Use the task's generation resource allowance. Load each changed B once.
Land aframe21 only on a named acceptance gain with nothing accepted lost.
Otherwise diagnose the new refusal with short register/branch context.
