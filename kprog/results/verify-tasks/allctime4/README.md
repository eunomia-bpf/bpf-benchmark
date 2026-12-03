# arm64 MIR compaction integration checkpoint

Production candidate d79749c102 is committed in the allctime4 task worktree:
52 additions and one deletion in kprog/verifier_shaping.py, zero test lines.
It has not landed. Design reference: design.md step 2, the faithful
interpreter specialized into B for the stock verifier.

## Diagnosis and implementation

The predecessor c48aec208e defined compact_mir_debug without calling it.
Its fresh generations therefore exercised the uncompressed emission path.
Connecting that function changed BTF and line records on all five samples;
those diagnostic objects were not loaded. The current implementation keeps
argument variables, types, source-location identities, discriminator chains,
inlinedAt chains and labels. It flattens ordinary lexical parents and removes
unreachable retained local-variable metadata. Arm64 frame_allocation calls it.

Five retained before-MIR inputs passed through the actual frame_allocation
entry with the frontend step supplied by their retained MIR. Actual llc-18
emission followed. bsame.py reports same against both each uncompressed
same-source object and the previously loaded allctime3 candidate. Full
function and line records also match. These B objects retain their existing
accepted verdicts without another load. Production generation was not rerun
for these samples. Integration details and commands are in evidence.json.

| Application / named cohort | Before accepted / refused | After accepted / refused |
| --- | --- | --- |
| BCC: post-80LhYn, post-OgtDO4, post-d5zFH7, post-qyiA5g, post-xRmL2O | 5 / 0 | 5 / 0, retained |
| Tetragon: post-7d0EC6 | 0 / 1 | 0 / 1, retained |

Prior sample loads used kprog/verify at c48aec208e. Their vlog.py summaries
are accepted with 8, 7, 8, 8 and 8 processed instructions. The prior
post-7d0EC6 verdict is refused at B0, invalid write to stack R10 off=-592
size=8, processed=1. No new program load occurred in this session.
Application-wide counts remain with the coordinator census.

## Large emission

Retained input /var/tmp/kprog-tmp/allctime/post-7d0EC6.ordered.mir:
677444 metadata nodes become 87755, 115986839 bytes become 54711790 bytes;
compaction took 2.639256489 seconds. All 43529 DILocation definitions,
retained DILabel definitions and all 164 asm-goto target markers remain.
Nondefinition text matches exactly; compaction is idempotent.
llc is still running; its completion time is pending.
The earlier prune-only diagnostic's elapsed time and SIGTERM return code
are retained separately in evidence.json. Only that session-owned llc was
stopped. The flat-scope emission remains running if emit.json is absent.
The profiling attempt records perf: command not found in raw profile.log.

## Exact next step

First poll /workspaces/kprog-raw/allctime4/emit.json and probe-flat.log.
Probe driver PID 1757755, llc PID 1757796. Production candidate and imports
are under /var/tmp/kprog-worktrees/kprog-allctime4; preserve it until the
large-emission result is reviewed. If it meets the emission goal, land with
bash /workspaces/.agent-state/kprog-lanes/coordinator/wt.sh land allctime4
and record the resulting master hash. Do not land the predecessor's unused
function on top of this implementation.

Preserve the separate allctime3 generation and its worktree while it runs:
launcher 1719184, service 1719234, clang 1719349. It began at c48aec208e,
and currently remains in the frontend. Poll raw allctime3/gen/*post-7d0EC6/gen.json.
When generated, use raw allctime3/pack-ready.py to compare retained B first;
a changed B is transferred once with laptop cx/allctime3/transfer.ps1 to the
existing Spark guest. Read its new log with vlog.py before diagnosis.
The allctime3 worktree can be dropped after that generation no longer needs
its source paths; its production candidate is replaced by allctime4.

Raw evidence: /workspaces/kprog-raw/allctime4/. Existing cohort processes,
stock checker, P and frozen application timing settings were preserved.
Outstanding: completed large-emission timing, production landing, and the
pending predecessor generation/verdict. No infrastructure blocker observed
for emission or the retained generation.
