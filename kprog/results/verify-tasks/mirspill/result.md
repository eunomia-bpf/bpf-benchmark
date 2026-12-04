# MIR constant spill compaction checkpoint

Recorded 2026-12-04T09:27:44.002599+00:00.

The candidate implements constant spill rematerialization and shared x86/arm64 frame compaction. A legacy PEI probe supplies actual frameInfo.stackSize; functions at or below 512 B keep their original architecture path. Constant facts are restricted to full-width, non-address-taken eligible spill cells. Pointer-capable and guard spill offload is not implemented. Source P, loader, kernel, checker and performance settings have zero changes.

Source parent: `d3303002238d3efb8dd036de75bb94ad12a8f068`. Candidate SHA-256: `cfe8e4c20cca7665dbb92e228a62488523a487103a19de67ca88a6c29c4d6fb6`. The candidate is unlanded in `/var/tmp/kprog-worktrees/kprog-mirspill`; `candidate.patch` preserves its exact diff. Production diff: 179 additions, 17 deletions. The task has not yet recorded an acceptance gain and has not landed production.

## Requests and counts

Named cohort: x86 post-MtIuQx (Tracee), post-EFJCpH and post-Gx6qG2 (Tetragon); arm64 post-TNNfTY (Tracee), post-JJoagQ (Tetragon). post-Gx6qG2 already has a retained xregress5 acceptance and gets zero generation/reloads here. Pilot acceptance counts before/after this checkpoint: Tetragon 1/3 -> 1/3, Tracee 0/2 -> 0/2. The other four requests retain their earlier refusals pending candidate verdicts. These are pilot counts across the two architectures, not a new all-program census.

Legacy-path allocated frame sizes observed in the final-candidate pipeline: post-MtIuQx 1000 B; post-TNNfTY 520 B. Layer-1/2 final frame sizes and post-EFJCpH/post-JJoagQ baseline allocations are pending `metrics.json`. The original task's 636/680/1108 B figures describe spill allocation, not this PEI stackSize measurement. `early-frames.json`, when present, is an intermediate legacy-path observation, not a completed final-candidate frame result.

## Checks and generation

`check.log` records constant/unknown values, call clobbers, partial access, address-taking, uninitialized reads, equal/unequal CFG joins, register aliases and propagation through an ineligible cell. All pass. Source syntax and diff whitespace checks pass. Focused source review resolved ineligible-cell propagation and the small-frame gate; no remaining semantic blocker was reported for Layers 1/2. Layer 3 remains to be implemented.

The four final-candidate generations are running.

The pre-review generation was stopped before any load; its logs and one generated arm64 object remain under `/workspaces/kprog-raw/mirspill/gen-arm64`. Those objects are not load inputs. Final candidates are exclusively `gen-v2-x86` and `gen-v2-arm64`, with source digest in candidate-v2-sha256.txt.

## Exact next step

1. Read `/workspaces/kprog-raw/mirspill/gen-v2-x86.log`, `gen-v2-arm64.log`, `load-x86.log`, `load-arm64.log`, and `metrics.log`; inspect the live PIDs in checkpoint.json. Generation, frame measurement and load orchestration remain running. Estimated completion is around 09:50 UTC on 2026-12-04; use the logs for actual completion.
2. Keep the current worktree and source unchanged while generation runs. Load scripts wait for generation, compare with the most recent retained B through bsame.py, claim through vindex.py, load each new B once, then add its observation. Do not start duplicate load scripts. If interrupted after a claim, reconcile its retained guest output before any further load.
3. Start from `/workspaces/kprog-raw/mirspill/load-plan-x86.json`, `load-plan-arm64.json`, and `metrics.json` for completed verdicts and actual per-layer stack sizes. The load plans retain verify source commit and binary identity. Use vlog.py for compact checker summaries.
4. When a named pilot gains, commit kprog/verifier_shaping.py with plain git commit in the existing worktree, citing the faithful-interpreter design sentence, then run `bash /workspaces/.agent-state/kprog-lanes/coordinator/wt.sh land mirspill`. The candidate has not met that landing condition at this checkpoint. Update this receipt through csub/commit.sh.
5. Implement Layer 3's type-aware scalar spill offload for still-oversized refused pilots, then select the remaining x86/arm64 frame-refusal cohort from the coordinator's current census. Start from rematerialize_constant_spills, automatic and frame_allocation in kprog/verifier_shaping.py and the xspill spill-origins receipt.

The worktree was created around 09:04 UTC and has a three-hour TTL. Raw outputs and scripts are durable at `/workspaces/kprog-raw/mirspill`; retained MIR/compiler products are under `/var/tmp/kprog-tmp/mirspill/retained`. No performance run occurred.

## Continuation mirspill2

Latest checkpoint: `kprog/results/verify-tasks/mirspill2/result.md`. Candidate `e35c51e74983dc0048c9d1cb77c6fa19ec97138a` is committed in the retained worktree and awaits a named gain. Layer 1/2 post-MtIuQx and post-TNNfTY were each loaded once and refused for their stack offsets; pilot counts remain Tetragon 1/3 and Tracee 0/2. Raw outputs are in `/workspaces/kprog-raw/mirspill2/`.
