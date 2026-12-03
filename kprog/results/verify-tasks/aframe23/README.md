# arm64 auxiliary frame continuation

Checkpoint 2026-12-03T14:34:22.268712+00:00. The retained named counts are Tetragon 0/33 -> 0/33 and Tracee 1/16 -> 1/16. programs.tsv records the latest measured or retained verdict for each request and marks pending generations. Application-wide counts come from the coordinator census.

The continued task worktree is /var/tmp/kprog-worktrees/kprog-aframe22, created 2026-12-03T13:27Z; its three-hour deadline is about 16:27Z. Raw records remain under /workspaces/kprog-raw/aframe22/. Production candidates are committed there and await a named acceptance gain:
- 141dc05cf5: preserve immediate arithmetic stack aliases and finite copied provenance (+22/-5).
- ab9b798e3d: end auxiliary lifetimes at complete helper writes (+7/-3).
- cddba7868f: retain lifetimes across native call alternatives (+2/-0).
- ebb3aad298: start saved-value storage at the first full write (+2/-1).
Current source: ebb3aad29800b1ecaab1e51332a51805b7b2276a. Verification-tool commit: c6db3ef927932077af2c9cbe7b9507c483d222f9.

The first candidate retained post-3JT6pR and post-7d0EC6 refusals at B6030, fp-528 size=8, processed=1611. Its post-BCcnzN result is a range refusal at B37402, processed=516287. The accepted post-NseALb control was bsame-identical after the helper-lifetime change and kept its verdict without another load.

The cddba7868f pilot B was compared with bsame.py and loaded once. post-3JT6pR refused at B193667, fp-520 size=4, processed=7112, reported stack=512. Its compiled frame reaches fp-608. helper-refusal-context.txt records the scalar/tag register state and branches around that instruction. No P-side defect is established.

The saved-value initialization change follows the design's faithful target-ISA specialization. Ordinary full stores populate the representative before setting its tag; complete private copies transfer the representative before transferring the tag. Initial scalar tags do not read the representative. This permits omitting initial stores while retaining volatile value reads and writes.

The changed post-NseALb B was compared and loaded once: accepted, processed=394163, stack=480. The generation continues serially through generation-requests.tsv (49 requests), using the task worktree's gen.py and the 16 GiB generation allowance. GEN_LOCK_HELD=1 selects the existing single-attempt path while the committed source stays fixed. duplicate-generation-stop.json records ending a repeated same-source predecessor compilation after its first completed B had been retained and loaded.

Exact next step: poll generation-noinit.log and gen-noinit/*/gen.json, then run pack-noinit.py. The laptop sync-noinit.py transfers changed B to spark1 /home/yunwei37/kprog-verify/aframe22-noinit and returns verdicts-noinit/; noinit-transfer-state.json records sent and received archives. Summarize new logs with vlog.py and inspect only the refusal context. Land with wt.sh land aframe22 on a named gain with no accepted request lost; otherwise continue the frame correction and retain each result. Preserve the existing source and generation processes until that decision.

Latest generation status: {"tetragon": {"pending": 33}, "tracee": {"generated": 1, "pending": 15}}.
